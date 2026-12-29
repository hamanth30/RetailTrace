import secrets
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.app import auth
from backend.app.db import Settings, session
from backend.app.main import create_app

root = "/api/v1/"
headers = {"X-RetailTrace": "1"}


def account(role="bdm"):
    return {
        "role": role,
        "bdm_code": "BDM009" if role == "bdm" else None,
        "username": "bdm009" if role == "bdm" else "manager",
        "user_id": uuid4(),
        "territory": None,
        "display_name": None,
    }


@pytest.fixture
def client():
    app = create_app(Settings(database_url=None))
    with TestClient(app, headers=headers) as c:
        yield c


@pytest.mark.parametrize("role", ["manager"])
def test_login(client, role, monkeypatch):
    db = MagicMock()
    user = account(role)
    password = secrets.token_urlsafe()
    encoded = auth.hasher.hash(password)
    assert encoded.startswith("$argon2id$") and auth.valid(encoded, password)
    assert not auth.valid(encoded, password + "x")
    client.app.dependency_overrides[session] = lambda: db
    found = db.execute.return_value.mappings.return_value.first
    found.return_value = user | {"password_hash": encoded}
    res = client.post(
        root + "auth/login", json={"username": user["username"], "password": password}
    )
    assert (
        res.status_code == 200
        and res.json()["role"] == role
        and "password_hash" not in res.json()
    )
    assert (
        "HttpOnly" in res.headers["set-cookie"]
        and "SameSite=strict" in res.headers["set-cookie"]
    )
    assert db.commit.called
    restored = MagicMock()
    monkeypatch.setattr(auth, "Session", lambda *_: restored)
    lookup = restored.__enter__.return_value.execute
    lookup.return_value.mappings.return_value.first.return_value = user
    assert client.get(root + "auth/me").status_code == 200
    sql = str(lookup.call_args.args[0])
    assert all(
        k in sql
        for k in ("is_active", "expires_at >", "revoked_at IS NULL", "token_digest")
    )
    assert client.post(root + "auth/logout", json={}).status_code == 200
    assert "revoked_at" in str(lookup.call_args.args[0])
    assert client.get(root + "auth/me").status_code == 401


def test_invalid(client):
    db = MagicMock()
    client.app.dependency_overrides[session] = lambda: db
    found = db.execute.return_value.mappings.return_value.first
    body = {"username": "manager", "password": secrets.token_urlsafe()}
    found.return_value = None
    unknown = client.post(root + "auth/login", json=body)
    assert "is_active" in str(db.execute.call_args.args[0])
    found.return_value = account() | {"password_hash": auth.dummy}
    wrong = client.post(root + "auth/login", json=body)
    assert (
        wrong.status_code == unknown.status_code == 401
        and wrong.json() == unknown.json()
    )
    assert (
        client.post(root + "auth/login", json=body | {"role": "manager"}).status_code
        == 422
    )
    assert (
        client.post(
            root + "auth/login",
            json=body,
            headers={"Origin": "https://invalid.example"},
        ).status_code
        == 403
    )
    assert (
        client.post(
            root + "auth/login", json=body, headers={"X-RetailTrace": ""}
        ).status_code
        == 403
    )
    assert (
        client.post(root + "auth/login", json={"password": "x" * 4097}).status_code
        == 413
    )


def test_limit():
    limit = auth.Throttle()
    for _ in range(10):
        limit.check("local")
    with pytest.raises(auth.HTTPException) as exc:
        limit.check("local")
    assert exc.value.status_code == 429


def test_missing(client):
    for path in (
        "bdms",
        "outlets",
        "planning-settings",
        "management/overview",
        "auth/me",
        "bdms/BDM009/visits",
    ):
        assert client.get(root + path).status_code == 401
    client.cookies.set(auth.cookie, "invalid")
    assert client.get(root + "auth/me").status_code == 401
    assert client.get("/openapi.json").status_code == 404


def test_scope(client, monkeypatch):
    client.app.dependency_overrides[auth.current] = lambda: account()
    db = MagicMock()
    client.app.dependency_overrides[session] = lambda: db
    for path in (
        "management/overview",
        "bdms/BDM001/beat-plans",
        "bdms/BDM001/visits",
        "bdms/BDM001/followups",
        "visits/" + str(uuid4()) + "?bdm_code=BDM001",
    ):
        assert client.get(root + path).status_code == 403
    assert client.get(root + "planning-settings").status_code == 200
    assert (
        client.post(
            root + "visits",
            json={"bdm_code": "BDM001", "outlet_code": "OA0595", "demo": True},
        ).status_code
        == 403
    )
    assert (
        client.patch(
            root + "followups/" + str(uuid4()),
            json={"bdm_code": "BDM001", "status": "completed"},
        ).status_code
        == 403
    )
    conn = MagicMock()
    monkeypatch.setattr(auth, "Session", lambda *_: conn)
    conn.__enter__.return_value.execute.return_value.first.return_value = None
    assert client.get(root + "outlets/OA0595/intelligence").status_code == 404
    db.execute.return_value.mappings.return_value.first.return_value = None
    assert (
        client.get(root + "visits/" + str(uuid4()) + "?bdm_code=BDM009").status_code
        == 404
    )
    db.scalar.return_value = None
    assert (
        client.patch(
            root + "followups/" + str(uuid4()),
            json={"bdm_code": "BDM009", "status": "completed"},
        ).status_code
        == 404
    )


def test_readonly(client):
    client.app.dependency_overrides[auth.current] = lambda: account("manager")
    for method, path in [
        ("PUT", "bdms/BDM009/beat-plans/2026-12-28"),
        ("POST", "visits"),
        ("PUT", "visits/" + str(uuid4())),
        ("PATCH", "followups/" + str(uuid4())),
    ]:
        assert client.request(method, root + path, json={}).status_code == 403
    assert client.get(root + "management/overview").status_code == 503


def test_rejected_session(client, monkeypatch):
    db = MagicMock()
    monkeypatch.setattr(auth, "Session", lambda *_: db)
    statement = db.__enter__.return_value.execute
    statement.return_value.mappings.return_value.first.return_value = None
    client.cookies.set(auth.cookie, secrets.token_urlsafe(32))
    assert client.get(root + "auth/me").status_code == 401
    query = str(statement.call_args.args[0])
    assert (
        "auth_sessions.revoked_at IS NULL" in query
        and "auth_sessions.expires_at > now()" in query
        and "app_users.is_active" in query
    )


def test_self_and_candidate(client, monkeypatch):
    client.app.dependency_overrides[auth.current] = lambda: account()
    db = MagicMock()
    client.app.dependency_overrides[session] = lambda: db
    db.execute.return_value.mappings.return_value.all.return_value = []
    assert client.get(root + "bdms/BDM009/visits").status_code == 200
    assert client.get(root + "outlets").status_code == 200
    assert "BDM009" in db.execute.call_args.args[0].compile().params.values()
    conn = MagicMock()
    monkeypatch.setattr(auth, "Session", lambda *_: conn)
    db.execute.return_value.mappings.return_value.first.return_value = {}
    assert client.get(root + "outlets/OA0595/billing").status_code == 200
    params = (
        conn.__enter__.return_value.execute.call_args.args[0].compile().params.values()
    )
    assert "OA0595" in params and "BDM009" in params


def test_manager_real_guard(client, monkeypatch):
    from backend.app.management import repository

    client.app.dependency_overrides[auth.current] = lambda: account("manager")
    client.app.dependency_overrides[session] = lambda: MagicMock()
    monkeypatch.setattr(repository, "load", lambda *_: ([], [], [], [], [], [], []))
    assert client.get(root + "management/overview").status_code == 200


@pytest.mark.parametrize(
    "enabled,env,host",
    [
        (False, "development", "127.0.0.1"),
        (True, "production", "127.0.0.1"),
        (True, "development", "192.0.2.1"),
    ],
)
def test_demo_disabled(enabled, env, host):
    app = create_app(Settings(database_url=None, assessment_demo=enabled, app_env=env))
    with TestClient(
        app, base_url="http://localhost", client=(host, 1234), headers=headers
    ) as c:
        assert c.get(root + "auth/profiles").json() == []
        assert (
            c.post(root + "auth/demo", json={"bdm_code": "BDM009"}).status_code == 403
        )


@pytest.mark.parametrize("hosted", [False, True])
def test_demo_switch(monkeypatch, hosted):
    from scripts.import_data import bdms, load

    rows = list(load()[bdms].values())
    staff = [{k: r[k] for k in ("bdm_code", "name", "territory")} for r in rows]
    options = {}
    url = "https://assessment.onrender.com" if hosted else "http://localhost"
    if hosted:
        options = {
            "app_env": "production",
            "render_external_hostname": "assessment.onrender.com",
        }
    settings = Settings(database_url=None, assessment_demo=True, **options)
    if hosted:
        # No engine or external connection during the test.
        monkeypatch.setattr("backend.app.main.engine_for", lambda _: MagicMock())
        from pydantic import SecretStr

        settings = settings.model_copy(update={"database_url": SecretStr("unused")})
    app = create_app(settings)
    db = MagicMock()
    monkeypatch.setattr(auth, "Session", lambda *_: db)

    def query(stmt):
        result = MagicMock()
        result.mappings.return_value = (
            staff if stmt.whereclause is None else MagicMock()
        )
        if stmt.whereclause is not None:
            result.mappings.return_value.first.return_value = next(
                (r for r in staff if r["bdm_code"] in stmt.compile().params.values()),
                None,
            )
        return result

    db.__enter__.return_value.execute.side_effect = query
    with TestClient(
        app,
        base_url=url,
        client=("192.0.2.1" if hosted else "127.0.0.1", 1234),
        headers=headers,
    ) as c:
        if hosted:
            assert c.get(root + "health").status_code == 200
            assert c.get(root + "management/overview").status_code == 401
            assert "www-authenticate" not in c.get(root + "auth/me").headers
            assert (
                c.get(
                    root + "auth/profiles", headers={"Host": "other.invalid"}
                ).status_code
                == 400
            )
            assert (
                c.post(
                    root + "auth/demo",
                    headers={"Origin": "https://other.invalid"},
                    json={"bdm_code": "BDM009"},
                ).status_code
                == 403
            )
            c.headers["Origin"] = url
        assert len(c.get(root + "auth/profiles").json()) == 12

        def choose(code, **kw):
            return c.post(root + "auth/demo", json={"bdm_code": code, **kw})

        assert choose("BDM009", role="manager").status_code == 422
        assert choose("BDM999").status_code == 404
        response = choose("BDM009")
        assert response.json()["role"] == "bdm"
        if hosted:
            assert "Secure" in response.headers["set-cookie"]
        first = c.cookies.get(auth.cookie)[5:]
        assert c.get(root + "auth/me").json()["bdm_code"] == "BDM009"
        assert c.get(root + "management/overview").status_code == 403
        assert c.get(root + "bdms/BDM001/visits").status_code == 403
        assert choose("BDM001").status_code == 200
        assert app.state.demo.resolve(first) is None
        assert c.get(root + "auth/me").json()["bdm_code"] == "BDM001"
        assert c.post(root + "auth/logout", json={}).status_code == 200
        assert not app.state.demo.entries
        assert choose("BDM009").status_code == 200
        monkeypatch.setattr(auth, "monotonic", lambda: float("inf"))
        assert c.get(root + "auth/me").status_code == 401


def test_render_demo_opt_in(monkeypatch):
    from pydantic import SecretStr

    monkeypatch.setattr("backend.app.main.engine_for", lambda _: MagicMock())
    settings = Settings(
        app_env="production",
        assessment_demo=False,
        render_external_hostname="assessment.onrender.com",
    ).model_copy(update={"database_url": SecretStr("unused")})
    with TestClient(
        create_app(settings), base_url=settings.hosted_origin, headers=headers
    ) as c:
        assert c.get(root + "auth/profiles").json() == []
        assert (
            c.post(root + "auth/demo", json={"bdm_code": "BDM009"}).status_code == 403
        )
