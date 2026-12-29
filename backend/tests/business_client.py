"""Old business tests isolate routing from the new session dependency."""

from fastapi import Request
from fastapi.testclient import TestClient as Client

from backend.app.auth import authorize, manager_only


def actor(request: Request):
    request.state.actor = {"role": "bdm", "bdm_code": "BDM009"}


def TestClient(app, **kwargs):
    app.dependency_overrides[authorize] = actor
    app.dependency_overrides[manager_only] = lambda: None
    return Client(app, headers={"X-RetailTrace": "1"}, **kwargs)
