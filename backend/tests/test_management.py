from collections import Counter
from contextlib import nullcontext
from datetime import UTC, date, datetime
from types import SimpleNamespace

import pytest

from backend.app.db import Settings, session
from backend.app.main import create_app
from backend.app.management import repository
from backend.app.management.models import Filters
from backend.app.management.service import (
    detail,
    matches,
    outcomes,
    progress,
    report,
    review,
    summary,
)
from backend.app.planning.models import Plan
from backend.tests.business_client import TestClient
from scripts.calibrate import DAY, local
from scripts.import_data import bdms, billing, load, visits

TODAY = date(2026, 12, 27)
WEEK = date(2026, 12, 28)


@pytest.fixture(scope="module")
def source():
    data = load()
    grouped = Counter((v["bdm_code"], v["outlet_code"]) for v in data[visits].values())
    return (
        local(),
        list(data[billing].values()),
        [(b, k, n) for (b, k), n in grouped.items()],
        [
            {k: r[k] for k in ("bdm_code", "name", "territory")}
            for r in data[bdms].values()
        ],
        [],
        [],
        [],
    )


def run(source, **kwargs):
    return report(Filters(**kwargs), DAY, TODAY, *source)


def test_historical_separation(source):
    r = run(source)
    assert r.history == {
        "outlets": 820,
        "positive": 492,
        "without_positive": 328,
        "ambiguous": 46,
        "visits": 5904,
        "unique": 819,
    }
    assert sum(b["candidates"] for b in r.managers) == 820
    assert sum(p["count"] for p in r.priorities) == 820
    assert r.activity["started"] == 0 and not r.outcomes


def test_observations(source):
    july = run(source).months[-1]
    assert july["zero"] == 6 and july["missing"] == 535 and july["positive"] == 279
    assert july["value"] == 332743000 and july["units"] == 3696
    assert run(source, bdm="BDM999").months[-1]["value"] is None


def test_manager(source):
    a = run(source, bdm="BDM009")
    assert a.history == run(source, territory="Trichy").history
    assert len(a.managers) == 1 and all(r["candidate"] == "BDM009" for r in a.records)
    assert run(source, territory="Trichy", bdm="BDM001").total == 0


def test_paging(source):
    a = run(source, category="recovery", band="High")
    assert (
        a.total == 4
        and run(source, limit=2, offset=1, category="recovery", band="High").records
        == a.records[1:3]
    )
    assert not run(source, offset=820).records


def test_empty():
    r = run(([], [], [], [], [], [], []))
    assert r.history["outlets"] == 0 and not r.months and not r.records


def test_schedule():
    p = Plan(
        bdm_code="BDM009",
        week=WEEK,
        revision=4,
        capacity=10,
        items=[
            {
                "outlet_code": "OA0595",
                "source": "recovery",
                "day": "2026-12-29",
                "status": "planned",
                "history": [],
                "completion": "demo",
            },
            {
                "outlet_code": "OA0361",
                "source": "coverage",
                "day": "2026-12-31",
                "status": "cancelled",
                "history": [],
            },
        ],
    )
    assert progress(p) == {
        "scheduled": 2,
        "active": 1,
        "completed": 1,
        "pending": 0,
        "remaining": 9,
        "demos": 1,
        "cancelled": 1,
        "rescheduled": 0,
    }
    p.items[1].status = "rescheduled"
    assert progress(p)["rescheduled"] == 1 and progress(p)["active"] == 2


def test_mode_date_boundary():
    row = {
        "started_at": datetime(2026, 12, 26, 18, 30, tzinfo=UTC),
        "demo": False,
        "week": None,
    }
    assert matches(row, Filters(start=TODAY, end=TODAY, linkage="unplanned"))
    assert not matches(row, Filters(linkage="planned"))
    assert not matches(row, Filters(mode="demo"))
    assert not matches(row, Filters(end=date(2026, 12, 26)))


def test_evidence():
    v = {
        "classification": "Demonstration signals",
        "location": {"overlap": False},
        "outlet_code": "OA0595",
        "demo": True,
        "status": "active",
        "landmark_text": "Demo landmark",
    }
    assert not review(v)
    v["location"]["overlap"] = True
    assert review(v)
    row = detail(v, {"OA0595": SimpleNamespace(outlet_name=None)})
    assert row["landmark_text"] == "Demo landmark" and "demo_code" not in row
    assert review({"classification": "Incomplete evidence"})


def test_reported():
    assert outcomes(
        [{"draft": {"answers": {"order": {"outcome": "Not discussed"}}}}]
    ) == [{"topic": "order", "outcome": "Not discussed", "count": 1}]
    assert summary([], [])["overdue"] == 0


def test_tasks(source):
    visit = {
        "id": 1,
        "bdm_code": "BDM009",
        "outlet_code": "OA0595",
        "demo": True,
        "week": WEEK,
        "status": "completed",
        "classification": "Demonstration signals",
        "location": None,
        "started_at": datetime(2026, 12, 26, tzinfo=UTC),
        "draft": {"answers": {}},
    }
    task = {
        "bdm_code": "BDM009",
        "session_id": 1,
        "due": date(2026, 12, 30),
        "status": "open",
    }
    args = (*source[:5], [visit], [task])
    assert run(args).activity["completed"] == 0
    assert run(args, mode="demo", view="followups", task="overdue").total == 0
    assert (
        report(
            Filters(mode="demo", view="followups", task="overdue"),
            DAY,
            date(2026, 12, 31),
            *args,
        ).total
        == 1
    )
    task["status"] = "completed"
    assert (
        report(
            Filters(mode="demo", view="followups", task="overdue"),
            DAY,
            date(2026, 12, 31),
            *args,
        ).total
        == 0
    )


def test_route(monkeypatch, source):
    app = create_app(Settings(database_url=None))
    path = "/api/v1/management/overview"
    with TestClient(app) as client:
        assert client.get(path).status_code == 503
        app.dependency_overrides[session] = lambda: SimpleNamespace(begin=nullcontext)
        monkeypatch.setattr(repository, "load", lambda *_: source)
        for query in (
            "start=2026-12-28&end=2026-12-27",
            "mode=both",
            "week=2026-12-29",
            "limit=101",
            "bdm=x",
            "unknown=x",
            "topic=madeup",
            "offset=-1",
        ):
            assert client.get(path + "?" + query).status_code == 422
        assert client.get(path + "?view=overview&limit=1").json()["total"] == 820
        assert client.post(path, json={}).status_code == 405
