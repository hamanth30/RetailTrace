from datetime import UTC, date, datetime
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from pydantic import ValidationError

from backend.app.db import Settings, session
from backend.app.domain.preparation import prepare
from backend.app.main import create_app
from backend.app.planning.rules import Conflict
from backend.app.visits import repository as repo
from backend.app.visits import service as svc
from backend.app.visits.evidence import classify, demo_code, distance, identify, locate
from backend.app.visits.models import Change, Close, Draft, Location, Start, Task
from backend.tests.business_client import TestClient
from scripts.calibrate import local
from scripts.import_data import load, outlets

cfg = Settings(database_url=None)
start = Start(bdm_code="BDM009", outlet_code="OA0595", demo=True)
now = datetime.now(UTC)


@pytest.fixture(scope="module")
def rows():
    return {r.outlet_code: r for r in local()}


@pytest.fixture(scope="module")
def pins():
    return {
        k: (float(v["latitude"]), float(v["longitude"]))
        for (k,), v in load()[outlets].items()
        if v["latitude"] is not None and v["longitude"] is not None
    }


@pytest.fixture
def row(rows):
    return {
        **start.model_dump(exclude={"acknowledge"}),
        "id": uuid4(),
        "status": "active",
        "started_at": now,
        "revision": 1,
        "landmark_text": None,
        "location_description": None,
        "landmark_recorded_at": None,
        "location": None,
        "identity": None,
        "draft": Draft().model_dump(),
        "checklist": prepare(rows["OA0595"]).model_dump(),
    }


def change(**values):
    return Change.model_validate(
        {"bdm_code": "BDM009", "revision": 1, "action": "save", "draft": {}, **values}
    )


def device(pin, accuracy=5):
    return Location(
        outcome="device",
        latitude=pin[0],
        longitude=pin[1],
        accuracy=accuracy,
        captured_at=now,
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("latitude", 91),
        ("longitude", -181),
        ("accuracy", 0),
        ("accuracy", float("nan")),
        ("captured_at", None),
    ],
)
def test_coordinates(pins, field, value):
    with pytest.raises(ValidationError):
        Location.model_validate({**device(pins["OA0099"]).model_dump(), field: value})


@pytest.mark.parametrize("one,two", [("OA0099", "OA0818"), ("OA0169", "OA0812")])
def test_adjacent(pins, one, two, row):
    assert distance(pins[one], pins[two]) == 0
    result = locate(device(pins[one]), False, pins, two, 50, 30)
    assert result["overlap"] and result["result"] == "within"
    assert identify(one, demo_code(two), True, {}) == "simulated mismatch"
    assert identify(one, demo_code(one), True, {}) == "simulated match"
    assert identify(one, demo_code(one), False, {}) == "unprovisioned"
    for key, landmark in ((one, "Demo entrance A"), (two, "Demo entrance B")):
        value = svc.changes(
            dict(row, outlet_code=key, demo=False),
            change(landmark_text=landmark),
            cfg,
            pins,
            now,
        )
        assert value["classification"] == "Incomplete evidence"
        assert value["landmark_text"] == landmark


def test_accuracy(pins):
    p = pins["OA0099"]
    for acc, expected in [(5, "within"), (100, "uncertain")]:
        assert (
            locate(device(p, acc), False, pins, "OA0099", 50, 30)["result"] == expected
        )
    assert locate(device(p), False, pins, "OA0595", 50, 30)["result"] == "outside"
    assert locate(device(p, 51), False, pins, "OA0099", 50, 70)["result"] == "uncertain"
    assert (
        classify(False, {"result": "within"}, {"result": "mismatch"})
        == "Conflicting evidence"
    )
    assert (
        classify(False, {"result": "within"}, {"result": "match"}) == "Multiple signals"
    )


@pytest.mark.parametrize(
    "outcome", ["denied", "timeout", "unsupported", "insecure", "unavailable", "device"]
)
def test_missing_location(row, pins, outcome):
    loc = device(pins["OA0099"]) if outcome == "device" else Location(outcome=outcome)
    row.update(demo=False, outlet_code="OA0400")
    saved = svc.changes(
        row,
        change(
            location=loc,
            landmark_text=" Demo landmark ",
            location_description="Demo entrance",
        ),
        cfg,
        pins,
        now,
    )
    assert saved["location"]["result"] == (
        "missing registered coordinates" if outcome == "device" else outcome
    )
    assert (
        saved["landmark_recorded_at"] == now
        and saved["classification"] == "Incomplete evidence"
    )
    assert "latitude" not in svc.public({**row, **saved})["location"]


@pytest.mark.parametrize(
    "name,n", [("landmark_text", 250), ("location_description", 500)]
)
def test_limits(name, n, row):
    assert svc.changes(row, change(**{name: "a" * n}), cfg, {}, now)[name] == "a" * n
    assert svc.changes(row, change(**{name: " "}), cfg, {}, now)[name] is None
    with pytest.raises(ValidationError):
        change(**{name: "a" * (n + 1)})
    with pytest.raises(ValidationError):
        change(**{name: "a\\x00b".replace("\\x00", chr(0))})


def test_separation(row, pins):
    with pytest.raises(ValueError):
        svc.changes(row, change(location=device(pins["OA0099"])), cfg, pins, now)
    with pytest.raises(ValueError):
        svc.changes(
            dict(row, demo=False),
            change(location={"outcome": "simulated"}),
            cfg,
            pins,
            now,
        )
    result = svc.changes(
        row,
        change(location={"outcome": "simulated"}, code=demo_code("OA0595")),
        cfg,
        pins,
        now,
    )
    assert result["classification"] == "Demonstration signals"
    assert "code" not in result["identity"]


def answers(row):
    return {
        q["id"]: {"outcome": "Not discussed"} for q in row["checklist"]["questions"]
    }


def test_complete(row):
    with pytest.raises(ValueError):
        svc.changes(
            row, change(action="complete", draft={"reason": "Demo"}), cfg, {}, now
        )
    with pytest.raises(ValueError):
        svc.changes(
            row,
            change(action="complete", draft={"answers": answers(row)}),
            cfg,
            {},
            now,
        )
    cmd = change(
        action="complete",
        draft={"answers": answers(row), "reason": "Demo"},
        landmark_text="Demo",
    )
    saved = svc.changes(row, cmd, cfg, {}, now)
    summary = svc.public({**row, **saved})
    assert (
        summary["status"] == "completed"
        and summary["seconds"] == 0
        and summary["landmark_text"] == "Demo"
    )
    assert summary["ended_at"] == now
    with pytest.raises(Conflict):
        svc.changes(summary, change(revision=2), cfg, {}, now)
    with pytest.raises(Conflict):
        svc.changes(row, change(revision=2), cfg, {}, now)


def test_abandon(row):
    saved = svc.changes(row, change(action="abandon"), cfg, {}, now)
    assert saved["ended_at"] == now and saved["status"] == "abandoned"
    with pytest.raises(Conflict):
        svc.changes({**row, **saved}, change(revision=2), cfg, {}, now)


@pytest.mark.parametrize(
    "bad",
    [
        {"order": {"outcome": "Commitment reported", "notes": "Demo"}},
        {"support": {"outcome": "Discussed"}},
        {"other": {"outcome": "Unknown"}},
    ],
)
def test_response(bad):
    with pytest.raises(ValidationError):
        Draft(answers=bad)


def test_tasks():
    with pytest.raises(ValidationError):
        Task(description=" ", due=date.today())
    with pytest.raises(ValidationError):
        Close(bdm_code="BDM009", status="open")
    with pytest.raises(ValidationError):
        Draft(tasks=[Task(description="Demo", due=date.today())] * 11)
    with pytest.raises(LookupError):
        db = MagicMock()
        db.scalar.return_value = None
        repo.close(db, uuid4(), Close(bdm_code="BDM009", status="completed"))


def test_candidates(rows):
    svc.eligible(rows["OA0595"], start)
    with pytest.raises(ValueError):
        svc.eligible(rows["OA0595"], start.model_copy(update={"bdm_code": "BDM001"}))
    assert {len(prepare(r).questions) for r in rows.values()} == {5}
    assert len({r.type for r in rows.values()}) == 4


def test_creation(monkeypatch, rows, row):
    db = MagicMock()
    monkeypatch.setattr(svc, "snapshot", lambda *a, **kw: None)
    monkeypatch.setattr(svc, "calculate", lambda *a: [rows["OA0595"]])
    with pytest.raises(Conflict):
        svc.start(db, cfg, start)
    db.scalar.return_value = None
    db.execute.return_value.mappings.return_value.one.return_value = row
    assert svc.start(db, cfg, start)["demo_code"] == demo_code("OA0595")


@pytest.mark.parametrize("status", [None, "cancelled"])
def test_link(row, status):
    db = MagicMock()
    db.scalar.return_value = status
    with pytest.raises(ValueError):
        repo.linked(db, dict(row, week=date(2026, 12, 28)), True)


def test_rollback(monkeypatch, row):
    db = MagicMock()
    monkeypatch.setattr(repo, "fetch", lambda *a: row)
    db.execute.side_effect = [None, RuntimeError("rollback")]
    body = change(
        action="complete",
        draft={
            "answers": answers(row),
            "reason": "Demo",
            "tasks": [{"description": "Demo", "due": "2026-12-30"}],
        },
    )
    with pytest.raises(RuntimeError):
        svc.update(db, cfg, row["id"], body)
    assert db.begin.return_value.__exit__.call_args.args[0] is RuntimeError


def test_api(monkeypatch, row):
    app = create_app(cfg)
    with TestClient(app, base_url="http://test/api/v1/") as client:
        assert client.post("visits", json=start.model_dump()).status_code == 503
        db = MagicMock()
        db.scalar.return_value = now
        app.dependency_overrides[session] = lambda: db
        for key in ("bdm_code", "outlet_code"):
            assert (
                client.post(
                    "visits", json={**start.model_dump(), key: "bad"}
                ).status_code
                == 422
            )
        assert (
            client.post(
                "visits",
                json=start.model_dump(),
                headers={"Origin": "https://invalid.example"},
            ).status_code
            == 403
        )
        assert client.post("visits", json={"x": "a" * 66000}).status_code == 413
        monkeypatch.setattr(repo, "fetch", lambda *a: row)
        monkeypatch.setattr(repo, "tasks", lambda *a: [])
        monkeypatch.setattr(repo, "store", lambda db, old, values: row.update(values))
        path = "visits/" + str(row["id"])
        assert (
            client.put(
                path, json=change(landmark_text="Demo landmark").model_dump()
            ).status_code
            == 200
        )
        assert (
            client.get(path + "?bdm_code=BDM009").json()["landmark_text"]
            == "Demo landmark"
        )
        assert client.put(path, json=change().model_dump()).status_code == 409


@pytest.mark.parametrize(
    "flag,expected", [(None, None), (True, "demo"), (False, "field")]
)
def test_plan_projection(flag, expected):
    from sqlalchemy.dialects.postgresql import dialect

    from backend.app.planning.models import Edit, Save
    from backend.app.planning.repository import read
    from backend.app.planning.rules import RuleError
    from backend.app.planning.rules import prepare as plan_change

    week = date(2026, 12, 28)
    db = MagicMock()
    header = MagicMock()
    header.mappings.return_value.first.return_value = {
        "week": week,
        "bdm_code": "BDM009",
        "revision": 3,
        "capacity": 10,
    }
    detail = MagicMock()
    stop = Edit(outlet_code="OA0595", source="recovery", day=date(2026, 12, 29))
    detail.mappings.return_value = [
        dict(stop.model_dump(), week=week, status="planned", history=[], demo=flag)
    ]
    db.execute.side_effect = [header, detail]
    result = read(db, "BDM009", week, 10)
    assert result.items[0].completion == expected
    sql = str(db.execute.call_args.args[0].compile(dialect=dialect()))
    assert "LEFT OUTER JOIN visit_sessions" in sql
    if expected:
        with pytest.raises(RuleError):
            plan_change(
                result,
                Save(
                    capacity=10,
                    revision=3,
                    confirm=True,
                    items=[stop.model_copy(update={"cancel": True, "reason": "Demo"})],
                ),
                {"OA0595": "Inferred"},
            )


def test_followup_read_and_finish(row):
    from sqlalchemy.dialects.postgresql import dialect

    db = MagicMock()
    repo.tasks(db, "BDM009", row["id"])
    assert "JOIN visit_sessions" in str(
        db.execute.call_args.args[0].compile(dialect=dialect())
    )
    body = Close(bdm_code="BDM009", status="completed")
    assert repo.close(db, uuid4(), body) == {"status": "completed"}


def test_matching_token_is_outlet_specific():
    from pydantic import SecretStr

    code = uuid4().hex
    mapping = {"OA0099": SecretStr(code), "OA0818": SecretStr(uuid4().hex)}
    assert identify("OA0099", code, False, mapping) == "match"
    assert identify("OA0818", code, False, mapping) == "mismatch"
    with pytest.raises(ValidationError):
        Settings(database_url=None, outlet_tokens=dict.fromkeys(mapping, code))
