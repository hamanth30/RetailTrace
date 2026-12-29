"""Small in-memory examples only. Never written to a database."""

from datetime import date, timedelta
from decimal import Decimal as D

import pytest
from pydantic import ValidationError

from backend.app.db import Settings, session
from backend.app.domain.priority import (
    Identity,
    Period,
    Policy,
    activity,
    compare,
    rank,
    recommend,
)
from backend.app.main import create_app
from backend.tests.business_client import TestClient
from scripts.calibrate import DAY, local


def periods(p, c):
    return [
        Period(month=date(2026, m, 1), value=v, units=1)
        for m, v in [(6, p), (7, c)]
        if v is not None
    ]


@pytest.mark.parametrize(
    "p,c,status,change,pct",
    [
        (100, 25, "decline", -75, -75),
        (100, 0, "decline", -100, -100),
        (0, 50, "zero_baseline", 50, None),
        (0, 0, "zero_baseline", 0, None),
        (100, 125, "growth", 25, 25),
        (2, 2, "flat", 0, 0),
        (None, 4, "previous_missing", None, None),
        (3, None, "current_missing", None, None),
        (None, None, "both_missing", None, None),
        (-1, 7, "unsupported", None, None),
        ("0.03", "0.02", "decline", D("-0.01"), D("-33.33")),
    ],
)
def test_comparisons(p, c, status, change, pct):
    b = compare(periods(p, c), DAY)
    assert (b.status, b.change, b.percent) == (status, change, pct)


def test_calendar():
    midmonth = compare(periods(1, 2), date(2026, 7, 15))
    assert midmonth.current is None and midmonth.previous.value == 1
    assert compare([], date(2026, 1, 31)).previous_month == date(2025, 12, 1)
    assert compare(periods(1, 2), date(2026, 6, 30)).observed_months == 1
    with pytest.raises(ValueError):
        compare(periods(1, 2) * 2, DAY)
    with pytest.raises(ValueError):
        activity(DAY, 1, DAY + timedelta(days=1), 0)


def example(p=None, c=None, days=15, key="A", assignment="Inferred"):
    identity = Identity(
        outlet_code=key,
        outlet_name=None,
        type="example",
        reporting_town="example",
        candidate="example",
        assignment=assignment,
    )
    return recommend(
        identity,
        periods(p, c),
        activity(
            DAY,
            1,
            DAY - timedelta(days=days) if days is not None else None,
            int(days is not None and days < 30),
        ),
        DAY,
    )


def test_recovery():
    r = example(2108080, 1054040)
    assert r.score == 60 and r.category == "recovery"
    assert r.evidence_present == 4 and r.visits.days == 15
    assert sum(f.points for f in r.factors) == r.score
    assert "-50.00%" in r.reasons[0]


def test_zero():
    r = example(3000000, 0, 90)
    assert r.score == 100
    assert [f.name for f in r.factors] == ["explicit_zero", "recency", "potential"]
    assert all(f.normalized == 1 for f in r.factors)
    assert example(0, 0).category == "coverage"


def test_coverage():
    r = example()
    assert r.score == 25 and r.category == "coverage" and r.evidence_present == 1
    assert r.billing.latest_observed is None
    assert "No billing records" in r.reasons[0]
    assert example(days=0).score == 0
    assert example(days=45).priority == "High"
    assert example(days=None).priority == "Review"
    assert example(-1, 0).score is None


def test_unvisited():
    r = example()
    item = recommend(r, [], activity(DAY, 0, None, 0), DAY)
    assert (
        item.visits.no_recorded_visits
        and item.score == 100
        and item.visits.days is None
    )
    assert item.evidence_present == 0 and "No recorded visit" in " ".join(item.reasons)


def test_ties_and_ambiguity():
    a = example(key="A", assignment="Ambiguous")
    b = example(key="B")
    assert "Confirm territory" in a.reasons[0]
    assert a.score == b.score
    assert rank([a, b]) == rank([b, a])
    assert [(r.outlet_code, r.rank) for r in rank([b, a])] == [("A", 1), ("B", 2)]


@pytest.mark.parametrize(
    "bad",
    [
        {"cap": 0},
        {"medium": 76},
        {"high": 101},
        {"recovery_days": -2},
        {"loss": 51},
        {"coverage_age": 0},
    ],
)
def test_invalid_policy(bad):
    with pytest.raises(ValidationError):
        Policy(**bad)


@pytest.fixture(scope="module")
def rows():
    return local()


def test_snapshot(rows):
    assert len(rows) == 820
    assert all(
        0 <= r.score <= 100 and sum(f.points for f in r.factors) == r.score
        for r in rows
    )
    assert sum(r.assignment == "Ambiguous" for r in rows) == 46
    sample = {r.outlet_code: r for r in rows}
    assert sample["OA0595"].score == D("81.78")
    assert sample["OA0057"].category == "coverage"
    assert sample["OA0101"].billing.current.value == 0


@pytest.fixture
def api(monkeypatch, rows):
    app = create_app(Settings(database_url=None))
    app.dependency_overrides[session] = lambda: None

    def results(db, day, code=None):
        if code is None:
            return rows
        return [r for r in rows if r.candidate == code] or None

    monkeypatch.setattr("backend.app.recommendations.recommendations", results)
    with TestClient(app, base_url="http://test/api/v1/") as client:
        yield client


def test_filter_and_rank(api):
    path = "bdms/BDM009/recommendations"
    query = (
        "?category=recovery&priority=High&town=Trichy&outlet_type=Mobile%20Specialist"
    )
    assert api.get(path + query).json() == [api.get("outlets/OA0595/priority").json()]
    assert api.get(path + "/summary" + query).json()["total"] == 1
    assert api.get(path + "/summary").json()["total"] == 73
    first = api.get(path + "?limit=2").json()
    assert (
        first
        == api.get(path + "?limit=1").json()
        + api.get(path + "?offset=1&limit=1").json()
    )


@pytest.mark.parametrize(
    "path,status",
    [
        ("bdms/BDM999/recommendations", 404),
        ("bdms/bad/recommendations", 422),
        ("outlets/bad/priority", 422),
        ("outlets/OA9999/priority", 404),
        ("bdms/BDM009/recommendations?limit=0", 422),
        ("bdms/BDM009/recommendations?category=other", 422),
        ("bdms/BDM009/recommendations?priority=urgent", 422),
    ],
)
def test_invalid(api, path, status):
    assert api.get(path).status_code == status


def test_unavailable():
    with TestClient(create_app(Settings(database_url=None))) as client:
        assert client.get("/api/v1/bdms/BDM009/recommendations").status_code == 503
