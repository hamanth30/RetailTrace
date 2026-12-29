from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from backend.app.db import Settings, session
from backend.app.main import create_app
from backend.tests.business_client import TestClient
from scripts.import_data import bdms, billing, convert, headers, load, outlets, visits


def test_source():
    with pytest.raises(ValueError):
        headers(bdms, iter([["bad"]]))
    assert convert("Visit Date", "05/06/2026") == date(2026, 6, 5)
    assert convert("Value", "0.01") == Decimal("0.01")
    assert convert("Check In", "") is None
    data = load()
    assert list(map(len, data.values())) == [12, 820, 2142, 5904]
    assert sum(x["latitude"] is None for x in data[outlets].values()) == 108
    assert sum(x["check_in"] is None for x in data[visits].values()) == 14
    assert any(x["value"] == 0 for x in data[billing].values())
    assert all(
        (code,) in data[outlets]
        for code in ["OA0595", "OA0099", "OA0818", "OA0169", "OA0812"]
    )
    assert data[visits]["V05591",]["bdm_code"] == "BDM009"
    assert all(("OA0595", date(2026, m, 1)) in data[billing] for m in [6, 7])


def test_settings():
    with pytest.raises(ValidationError):
        Settings(database_url="invalid")
    with pytest.raises(ValidationError):
        Settings(api_prefix="bad", database_url=None)


def test_api():
    app = create_app(Settings(database_url=None, api_prefix="/api/v1"))
    with TestClient(app, base_url="http://test/api/v1/") as client:
        assert client.get("health").json() == {"status": "ok"}
        origin = "http://127.0.0.1:5173"
        response = client.get("ready", headers={"Origin": origin})
        assert response.status_code == 503
        assert response.headers["access-control-allow-origin"] == origin
        assert client.get("bdms").json() == {"detail": "Service unavailable"}
        app.dependency_overrides[session] = lambda: None
        for path in ["bdms/bad", "outlets/bad", "outlets?limit=101", "bdms?offset=-1"]:
            assert client.get(path).status_code == 422
        assert len(app.openapi()["paths"]) == 27
