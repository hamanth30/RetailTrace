"""Planning rules with actual supplied identifiers. Repository calls are mocked."""

from datetime import date, timedelta
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from backend.app.db import Settings, session
from backend.app.main import create_app
from backend.app.planning import service
from backend.app.planning.models import Edit, Plan, Save
from backend.app.planning.rules import Conflict, RuleError, prepare, validate_week
from backend.tests.business_client import TestClient
from scripts.calibrate import local

WEEK = date(2026, 12, 28)
CODE = "BDM009"
ROOT = "/api/v1/bdms/BDM009/beat-plans/"
PATH = ROOT + str(WEEK)
EMPTY = Plan(bdm_code=CODE, week=WEEK, capacity=10, revision=0, items=[])
STOP = Edit(outlet_code="OA0595", source="recovery", day=WEEK)
VALID = {"OA0595": "Inferred"}


def change(*items, **overrides):
    args = {"capacity": 10, "revision": 0, "items": items, "confirm": True}
    return Save(**(args | overrides))


def test_week():
    validate_week(WEEK, 0)
    validate_week(WEEK + timedelta(days=6), 6)
    with pytest.raises(RuleError):
        validate_week(WEEK + timedelta(days=1), 0)


def test_capacity_and_eligibility():
    group = [r for r in local() if r.candidate == CODE]
    other = next(r for r in group if r.assignment == "Ambiguous")
    item = Edit(outlet_code=other.outlet_code, source="manual", day=WEEK)
    eligible = {r.outlet_code: r.assignment for r in group}
    with pytest.raises(RuleError, match="outside"):
        prepare(EMPTY, change(item), VALID)
    with pytest.raises(RuleError, match="Acknowledge"):
        prepare(EMPTY, change(item), eligible)
    with pytest.raises(RuleError, match="above-target"):
        prepare(
            EMPTY, change(STOP, item, capacity=1, acknowledge_ambiguous=True), eligible
        )
    result = prepare(
        EMPTY,
        change(STOP, item, capacity=1, acknowledge_ambiguous=True, allow_overflow=True),
        eligible,
    )
    assert result.remaining == -1 and result.planned == 2
    assert (
        sum(
            r.billing.current is not None
            and r.billing.current.value == 0
            and r.category == "recovery"
            for r in local()
        )
        == 6
    )


@pytest.mark.parametrize("day", [-1, 7])
def test_invalid_day(day):
    with pytest.raises(RuleError):
        prepare(
            EMPTY,
            change(STOP.model_copy(update={"day": WEEK + timedelta(days=day)})),
            VALID,
        )


def test_duplicated():
    with pytest.raises(RuleError):
        prepare(EMPTY, change(STOP, STOP), VALID)
    saved = prepare(EMPTY, change(STOP), VALID)
    with pytest.raises(Conflict):
        prepare(saved, change(STOP), VALID)
    with pytest.raises(RuleError):
        prepare(saved, change(revision=1), VALID)


def test_transitions():
    saved = prepare(EMPTY, change(STOP), VALID)
    assert saved.items[0].status == "planned"
    moved = STOP.model_copy(
        update={"day": WEEK + timedelta(days=6), "reason": "Change of day"}
    )
    rescheduled = prepare(saved, change(moved, revision=1), VALID)
    assert rescheduled.items[0].status == "rescheduled"
    assert rescheduled.items[0].history[0]["from"] == WEEK.isoformat()
    cancelled = prepare(
        rescheduled,
        change(moved.model_copy(update={"cancel": True}), revision=2),
        VALID,
    )
    assert cancelled.remaining == 10 and len(cancelled.items[0].history) == 2
    with pytest.raises(RuleError):
        prepare(cancelled, change(moved, revision=3), VALID)
    with pytest.raises(RuleError):
        prepare(
            saved, change(STOP.model_copy(update={"cancel": True}), revision=1), VALID
        )


@pytest.mark.parametrize(
    "bad",
    [{"capacity": 0}, {"capacity": False}, {"revision": -1}, {"status": "completed"}],
)
def test_payload(bad):
    with pytest.raises(ValidationError):
        change(STOP, **bad)


def test_transaction_exit(monkeypatch):
    db = MagicMock()
    db.begin.return_value.__exit__.return_value = False
    monkeypatch.setattr(service.repo, "read", lambda *args: EMPTY)
    monkeypatch.setattr(service.repo, "eligible", lambda *args: VALID)

    def fail(*args):
        raise RuntimeError("rollback")

    monkeypatch.setattr(service.repo, "store", fail)
    with pytest.raises(RuntimeError):
        service.execute(db, CODE, WEEK, Settings(database_url=None), change(STOP))
    assert db.begin.return_value.__exit__.call_args.args[0] is RuntimeError


def test_routes(monkeypatch):
    app = create_app(Settings(database_url=None))
    body = change(STOP).model_dump(mode="json")
    with TestClient(app) as client:
        assert client.get(PATH).status_code == 503
        assert client.put(PATH, json=body).status_code == 503
        app.dependency_overrides[session] = lambda: MagicMock()
        monkeypatch.setattr(service.repo, "read", lambda *args: EMPTY)
        monkeypatch.setattr(service.repo, "eligible", lambda *args: VALID)
        monkeypatch.setattr(service.repo, "store", lambda db, old, new: new)
        assert client.get(PATH).json()["revision"] == 0
        assert client.get(PATH.replace(CODE, "bad")).status_code == 422
        assert client.get(ROOT + "2026-12-29").status_code == 422
        assert client.put(PATH, json=body | {"revision": 2}).status_code == 409
        assert client.put(PATH, json=body | {"confirm": False}).status_code == 422
        assert (
            client.put(
                PATH, json=body | {"items": [{"outlet_code": "bad"}]}
            ).status_code
            == 422
        )
        assert (
            client.put(
                PATH, json=body, headers={"Origin": "https://invalid.example"}
            ).status_code
            == 403
        )
        assert client.put(PATH, json=body).json()["revision"] == 1

        def missing(*args):
            raise LookupError

        monkeypatch.setattr(service.repo, "read", missing)
        assert client.get(PATH.replace(CODE, "BDM999")).status_code == 404


def test_saved_collection(monkeypatch):
    from backend.app.planning import routes

    app = create_app(Settings(database_url=None))
    db = MagicMock()
    app.dependency_overrides[session] = lambda: db
    with TestClient(app) as client:
        path = ROOT.rstrip("/")
        assert client.get(path + "?limit=101").status_code == 422
        assert client.get(path + "?offset=-1").status_code == 422
        db.scalar.return_value = None
        assert client.get(path).status_code == 404
        monkeypatch.setattr(routes, "saved_weeks", lambda db, code, page: [])
        assert client.get(path).json() == []
        assert "READ ONLY" in str(db.execute.call_args.args[0])


def test_batch_saved_headers():
    db = MagicMock()
    header = {"bdm_code": CODE, "week": WEEK, "revision": 4, "capacity": 10}
    result = service.repo.hydrate(db, CODE, [header])
    assert len(result) == 1 and db.execute.call_count == 1
    db.reset_mock()
    assert service.repo.hydrate(db, CODE, []) == [] and not db.execute.called
