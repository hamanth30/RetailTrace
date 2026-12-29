"""Local checks with actual source rows and no persistence."""

from collections import Counter
from datetime import date

import pytest

from backend.app import intelligence
from backend.app.db import Settings, session
from backend.app.domain.preparation import CHANNELS, prepare
from backend.app.main import create_app
from backend.tests.business_client import TestClient
from scripts.calibrate import DAY, local
from scripts.import_data import billing, load, outlets, visits


@pytest.fixture(scope="module")
def rows():
    return {r.outlet_code: r for r in local()}


@pytest.fixture(scope="module")
def source():
    return load()


@pytest.mark.parametrize("kind", list(CHANNELS))
def test_questions(rows, kind):
    rec = next(r for r in rows.values() if r.type == kind)
    prep = prepare(rec)
    assert prep == prepare(rec) and prep.outlet_type == kind
    assert [q.id for q in prep.questions] == [
        "performance",
        "blockers",
        "support",
        "collections",
        "order",
    ]
    assert all(q.text.endswith("?") for q in prep.questions)
    assert not any(c.isdigit() for c in prep.questions[3].text)


def test_signals(rows):
    def prompt(key):
        return prepare(rows[key]).questions[0].text

    assert "fell 63.56%" in prompt("OA0595") and "last recorded visit" in prompt(
        "OA0595"
    )
    assert "recorded as zero" in prompt("OA0101")
    assert "June billing was recorded as zero" in prompt("OA0570")
    assert "incomplete" in prompt("OA0057") and "fell" not in prompt("OA0057")


@pytest.mark.parametrize(
    "key", ["OA0595", "OA0057", "OA0101", "OA0175", "OA0103", "OA0570"]
)
def test_series(rows, source, key):
    rec = rows[key]
    months = intelligence.calendar(source[billing].values(), key, rec.billing)
    assert [m.month for m in months] == [date(2026, i, 1) for i in range(2, 8)]
    for m in months:
        original = source[billing].get((key, m.month), {})
        assert m.value == original.get("value") and m.units == original.get("units")
    if key in ("OA0057", "OA0175", "OA0103", "OA0570"):
        assert rec.billing.percent is None


@pytest.fixture
def client(monkeypatch, rows, source):
    def snapshot(db, day, outlet):
        assert day == DAY
        if outlet not in rows:
            return [], [], []
        r = rows[outlet]
        master = source[outlets][outlet,]
        identity = {
            **master,
            **r.model_dump(),
            "registered_location": master["latitude"] is not None
            and master["longitude"] is not None,
        }
        log = r.visits
        return (
            [identity],
            list(source[billing].values()),
            [(outlet, log.count, log.last, log.trailing_30_days)],
        )

    def timeline(db, key, day):
        return [
            v
            for v in source[visits].values()
            if v["outlet_code"] == key and v["visit_date"] <= day
        ]

    monkeypatch.setattr(intelligence, "snapshot", snapshot)
    monkeypatch.setattr(intelligence, "timeline", timeline)
    app = create_app(Settings(database_url=None))
    app.dependency_overrides[session] = lambda: None
    with TestClient(app, base_url="http://test/api/v1/outlets/") as test:
        yield test


def test_profile(client, rows):
    p = client.get("OA0595/intelligence").json()
    assert intelligence.Profile.model_validate(p).recommendation == rows["OA0595"]
    assert len(p["timeline"]) == 2 and p["recommendation"]["visits"]["days"] == 56
    assert not {"phone", "owner_name", "latitude", "longitude"} & p.keys()
    assert client.get("bad/intelligence").status_code == 422
    assert client.get("OA9999/intelligence").status_code == 404


def test_gaps(client, source, rows):
    for key, condition in [
        ("name", lambda r: not r.outlet_name),
        ("coordinates", lambda r: source[outlets][r.outlet_code,]["latitude"] is None),
        ("No visits", lambda r: not r.visits.count),
        (
            "visit details",
            lambda r: any(
                v["outlet_code"] == r.outlet_code and v["remarks"] is None
                for v in source[visits].values()
            ),
        ),
    ]:
        code = next(r.outlet_code for r in rows.values() if condition(r))
        p = client.get(code + "/intelligence").json()
        assert key in " ".join(p["gaps"])
        if key == "No visits":
            assert not p["timeline"]


def test_same_day(client, source):
    counts = Counter(
        (v["outlet_code"], v["visit_date"]) for v in source[visits].values()
    )
    key, day = next(k for k, n in counts.items() if n > 1)
    history = client.get(key + "/intelligence").json()["timeline"]
    assert (
        len({v["visit_id"] for v in history if v["visit_date"] == str(day)})
        == counts[key, day]
    )


def test_offline():
    with TestClient(create_app(Settings(database_url=None))) as api:
        assert api.get("/api/v1/outlets/OA0595/intelligence").status_code == 503


def test_profile_query_shape(rows, source):
    """Compile the actual repository statements without opening a connection."""
    from unittest.mock import MagicMock

    from sqlalchemy.dialects.postgresql import dialect

    code = "OA0595"
    r = rows[code]
    identity = {
        **source[outlets][code,],
        **r.model_dump(),
        "registered_location": True,
    }
    db = MagicMock()
    db.execute.return_value.mappings.return_value.all.side_effect = [
        [identity],
        list(source[billing].values()),
        [v for v in source[visits].values() if v["outlet_code"] == code],
    ]
    log = r.visits
    db.execute.return_value.all.return_value = [
        (code, log.count, log.last, log.trailing_30_days)
    ]
    assert intelligence.profile(db, code, DAY).recommendation == r
    sql = [
        str(call.args[0].compile(dialect=dialect()))
        for call in db.execute.call_args_list
    ]
    assert len(sql) == 5 and "READ ONLY" in sql[0]
    assert all(q.startswith("SELECT") and code not in q for q in sql[1:])
    assert "reporting_town = (SELECT" in sql[1]
    order = sql[-1].split("ORDER BY ")[1]
    assert (
        order.index("visit_date DESC")
        < order.index("check_in DESC NULLS LAST")
        < order.index("visit_id DESC")
    )
