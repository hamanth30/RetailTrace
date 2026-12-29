import re
import secrets
from collections import deque
from datetime import timedelta
from hashlib import sha256
from threading import Lock
from time import monotonic

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, SecretStr
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .auth_schema import sessions, users
from .directory import b, directory_query, o, staff, t
from .params import DB

router = APIRouter(prefix="/auth")
u, a = users.c, sessions.c
hasher = PasswordHasher()
dummy = hasher.hash(secrets.token_urlsafe(32))
cookie = "rt_session"


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: str = Field(min_length=1, max_length=64)
    password: SecretStr = Field(min_length=1, max_length=128)


class Throttle:
    def __init__(self):
        self.events = deque()
        self.lock = Lock()

    def check(self, ip):
        with self.lock:
            now = monotonic()
            while self.events and self.events[0][0] <= now - 60:
                self.events.popleft()
            if len(self.events) >= 60 or sum(k == ip for _, k in self.events) >= 10:
                raise HTTPException(429, "Try again later")
            self.events.append((now, ip))


def digest(token):
    return sha256(token.encode()).hexdigest()


def valid(encoded, password):
    try:
        return hasher.verify(encoded, password)
    except (VerificationError, InvalidHashError, ValueError):
        return False


profile = (
    select(
        u.user_id,
        u.username,
        u.role,
        u.bdm_code,
        b.name.label("display_name"),
        b.territory,
    )
    .select_from(users.outerjoin(b.bdm_code.table, u.bdm_code == b.bdm_code))
    .where(u.is_active)
)


class Selection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    bdm_code: str = Field(pattern="^BDM[0-9]{3}$")


class DemoSessions:
    def __init__(self):
        self.entries = {}
        self.lock = Lock()

    def issue(self, code, previous):
        token = secrets.token_urlsafe(32)
        with self.lock:
            now = monotonic()
            self.entries = {
                k: v
                for k, v in self.entries.items()
                if v[1] > now and k != digest(previous)
            }
            if len(self.entries) >= 256:
                raise HTTPException(429, "Demo busy")
            self.entries[digest(token)] = (code, now + 28800)
        return token

    def resolve(self, token):
        with self.lock:
            item = self.entries.get(digest(token))
            if item and item[1] > monotonic():
                return item[0]
            self.entries.pop(digest(token), None)

    def revoke(self, token):
        with self.lock:
            self.entries.pop(digest(token), None)


def enabled(request):
    cfg = request.app.state.settings
    if cfg.hosted_origin:
        return cfg.assessment_demo and cfg.app_env == "production"
    return (
        cfg.assessment_demo
        and cfg.app_env != "production"
        and request.url.hostname in ("localhost", "127.0.0.1", "::1")
        and request.client
        and request.client.host in ("127.0.0.1", "::1")
    )


def demo_user(row):
    return {
        "user_id": "demo-" + row["bdm_code"],
        "bdm_code": row["bdm_code"],
        "display_name": row["name"],
        "territory": row["territory"],
        "role": "bdm",
        "demo_access": True,
    }


@router.get("/profiles")
def profiles(request: Request):
    if not enabled(request):
        return []
    with Session(request.app.state.engine) as db:
        return [dict(r) for r in db.execute(staff).mappings()]


@router.post("/demo")
def demo(request: Request, response: Response, body: Selection):
    if not enabled(request):
        raise HTTPException(403, "Assessment disabled")
    with Session(request.app.state.engine) as db:
        row = db.execute(staff.where(b.bdm_code == body.bdm_code)).mappings().first()
    if not row:
        raise HTTPException(404, "Profile unavailable")
    previous = request.cookies.get(cookie, "")
    if previous and not previous.startswith("demo_"):
        raise HTTPException(409, "Sign out first")
    token = request.app.state.demo.issue(body.bdm_code, previous.removeprefix("demo_"))
    response.set_cookie(
        cookie,
        "demo_" + token,
        httponly=True,
        samesite="strict",
        secure=request.app.state.settings.app_env == "production"
        or request.url.scheme == "https",
        path=request.app.state.settings.api_prefix,
        max_age=28800,
    )
    return demo_user(row)


@router.post("/login")
def login(request: Request, response: Response, db: DB, body: Login):
    request.app.state.throttle.check(request.client.host if request.client else "")
    row = (
        db.execute(
            profile.add_columns(u.password_hash).where(
                u.role == "manager", u.username == body.username.strip().lower()
            )
        )
        .mappings()
        .first()
    )
    if (
        not valid(
            row["password_hash"] if row else dummy, body.password.get_secret_value()
        )
        or not row
        or row["role"] != "manager"
    ):
        raise HTTPException(401, "Invalid credentials")
    token = secrets.token_urlsafe(32)
    db.execute(
        sessions.insert().values(
            token_digest=digest(token),
            user_id=row["user_id"],
            expires_at=func.now() + timedelta(hours=8),
        )
    )
    db.commit()
    request.app.state.demo.revoke(request.cookies.get(cookie, "").removeprefix("demo_"))
    response.set_cookie(
        cookie,
        token,
        httponly=True,
        samesite="strict",
        secure=request.app.state.settings.app_env == "production"
        or request.url.scheme == "https",
        path=request.app.state.settings.api_prefix,
        max_age=28800,
    )
    return {k: v for k, v in row.items() if k != "password_hash"}


def current(request: Request):
    token = request.cookies.get(cookie, "")
    if token.startswith("demo_") and len(token) == 48 and enabled(request):
        code = request.app.state.demo.resolve(token[5:])
        if code:
            with Session(request.app.state.engine) as db:
                row = db.execute(staff.where(b.bdm_code == code)).mappings().first()
            if row:
                return demo_user(row)
    if not re.fullmatch("[a-zA-Z0-9_-]{43}", token):
        raise HTTPException(401, "Sign in required")
    with Session(request.app.state.engine) as db:
        row = (
            db.execute(
                profile.where(
                    a.user_id == u.user_id,
                    a.token_digest == digest(token),
                    a.expires_at > func.now(),
                    a.revoked_at.is_(None),
                )
            )
            .mappings()
            .first()
        )
    if not row:
        raise HTTPException(401, "Sign in required")
    return dict(row)


actor_dependency = Depends(current)


@router.get("/me")
def me(user=actor_dependency):
    return user


@router.post("/logout")
def logout(request: Request, response: Response, user=actor_dependency):
    response.delete_cookie(cookie, path=request.app.state.settings.api_prefix)
    if user.get("demo_access"):
        request.app.state.demo.revoke(request.cookies[cookie][5:])
        return {"status": "signed out"}
    with Session(request.app.state.engine) as db:
        revoke(db, request)
    return {"status": "signed out"}


def revoke(db, request):
    db.execute(
        sessions.update()
        .where(a.token_digest == digest(request.cookies[cookie]))
        .values(revoked_at=func.now())
    )
    db.commit()


def manager_only(user=actor_dependency):
    if user["role"] != "manager":
        raise HTTPException(403, "Access denied")


def authorize(request: Request, user=actor_dependency):
    request.state.actor = user
    if user["role"] == "manager":
        if request.method != "GET":
            raise HTTPException(403, "Read only")
        return
    if user["role"] != "bdm" or not user["bdm_code"]:
        raise HTTPException(403, "Access denied")
    code = user["bdm_code"]
    if (
        request.path_params.get("bdm_code", code) != code
        or request.query_params.get("bdm_code", code) != code
    ):
        raise HTTPException(403, "Access denied")
    key = request.path_params.get("outlet_code")
    if key:
        with Session(request.app.state.engine) as db:
            if not db.execute(
                directory_query(request.app.state.reference_date).where(
                    o.outlet_code == key, t.n == 1, t.candidate == code
                )
            ).first():
                raise HTTPException(404, "Record unavailable")


def acting(request, body):
    code = request.state.actor["bdm_code"]
    if body.bdm_code != code:
        raise HTTPException(403, "Access denied")
    return body.model_copy(update={"bdm_code": code})
