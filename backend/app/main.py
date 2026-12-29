import json
import logging
from contextlib import asynccontextmanager
from datetime import date, time
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import select

from . import auth
from .db import Settings, engine_for
from .directory import b, directory, o, staff, t, v
from .domain.priority import Identity
from .management.routes import router as management
from .params import DB, BCode, OCode, Paging
from .planning.routes import router as planner
from .recommendations import router as priorities
from .schema_v1 import billing, metadata
from .visits.routes import router as guided


class BDM(BaseModel):
    bdm_code: str
    territory: str
    name: str


Outlet = Identity


class Bill(BaseModel):
    month: date
    units: int
    value: Decimal


class Visit(BaseModel):
    visit_id: str
    bdm_code: str
    visit_date: date
    check_in: time | None
    duration_mins: int | None
    purpose: str | None


router = APIRouter()


def one(db, stmt):
    row = db.execute(stmt).mappings().first()
    if row is None:
        raise HTTPException(404, "Record unavailable")
    return row


public = APIRouter()


@public.get("/health")
def health():
    return {"status": "ok"}


@public.get("/ready")
def ready(db: DB):
    for table in metadata.sorted_tables:
        db.execute(select(table).limit(0))
    return {"status": "ready"}


@router.get("/bdms")
def managers(request: Request, db: DB, page: Paging) -> list[BDM]:
    return page.fetch(
        db,
        staff.where(b.bdm_code == request.state.actor["bdm_code"])
        if request.state.actor["role"] == "bdm"
        else staff,
    )


@router.get("/bdms/{bdm_code}")
def manager(bdm_code: BCode, db: DB) -> BDM:
    return one(db, staff.where(b.bdm_code == bdm_code))


@router.get("/bdms/{bdm_code}/outlets")
def assigned(bdm_code: BCode, db: DB, page: Paging) -> list[Outlet]:
    manager(bdm_code, db)
    return page.fetch(db, directory.where(t.n == 1, t.candidate == bdm_code))


@router.get("/outlets")
def stores(
    request: Request,
    db: DB,
    page: Paging,
    town: Annotated[str | None, Query(max_length=80)] = None,
) -> list[Outlet]:
    query = directory
    if request.state.actor["role"] == "bdm":
        query = query.where(t.n == 1, t.candidate == request.state.actor["bdm_code"])
    return page.fetch(db, query.where(o.reporting_town == town) if town else query)


@router.get("/outlets/{outlet_code}")
def store(outlet_code: OCode, db: DB) -> Outlet:
    return one(db, directory.where(o.outlet_code == outlet_code))


@router.get("/outlets/{outlet_code}/billing")
def bills(outlet_code: OCode, db: DB, page: Paging) -> list[Bill]:
    store(outlet_code, db)
    return page.fetch(
        db,
        select(billing)
        .where(billing.c.outlet_code == outlet_code)
        .order_by(billing.c.month.desc()),
    )


@router.get("/outlets/{outlet_code}/visits")
def history(outlet_code: OCode, db: DB, page: Paging) -> list[Visit]:
    store(outlet_code, db)
    return page.fetch(
        db,
        select(
            v.visit_id, v.bdm_code, v.visit_date, v.check_in, v.duration_mins, v.purpose
        )
        .where(v.outlet_code == outlet_code)
        .order_by(v.visit_date.desc(), v.visit_id.desc()),
    )


def create_app(settings: Settings):
    hosted = settings.hosted_origin
    if hosted:
        if settings.app_env != "production":
            raise RuntimeError("Render requires production mode")
        if not settings.database_url or settings.api_prefix != "/api/v1":
            raise RuntimeError("Check DATABASE_URL and API_PREFIX")
    origins = [hosted] if hosted else settings.cors_origins

    @asynccontextmanager
    async def lifespan(app):
        app.state.engine = engine_for(settings) if settings.database_url else None
        try:
            yield
        finally:
            if app.state.engine is not None:
                app.state.engine.dispose()

    api = FastAPI(title="RetailTrace", lifespan=lifespan, openapi_url=None)
    api.state.demo = auth.DemoSessions()
    api.state.throttle = auth.Throttle()

    @api.exception_handler(RequestValidationError)
    async def invalid(request, exc):
        return JSONResponse({"detail": "Invalid request"}, 422)

    @api.middleware("http")
    async def log_request(request: Request, call_next):
        if (
            hosted
            and request.url.path != settings.api_prefix + "/health"
            and request.url.hostname != settings.render_external_hostname
        ):
            return JSONResponse({"detail": "Unknown host"}, 400)
        try:
            if request.method in ("POST", "PUT", "PATCH"):
                if request.headers.get("X-RetailTrace") != "1":
                    return JSONResponse({"detail": "Invalid request"}, 403)
                origin = request.headers.get("origin")
                if (
                    origin
                    and origin not in origins
                    and (hosted or origin != str(request.base_url).rstrip("/"))
                ):
                    return JSONResponse({"detail": "Origin not allowed"}, 403)
                if request.method != "PUT" or "/visits/" in request.url.path:
                    if (
                        request.headers.get("content-type", "").split(";")[0]
                        != "application/json"
                    ):
                        return JSONResponse({"detail": "JSON required"}, 415)
                    if (
                        "content-length" not in request.headers
                        or int(request.headers["content-length"])
                        > (4096 if request.url.path.endswith("/login") else 65536)
                        or "transfer-encoding" in request.headers
                    ):
                        return JSONResponse({"detail": "Request too large"}, 413)
            response = await call_next(request)
        except Exception:  # noqa: BLE001 - sanitize at the process or HTTP boundary
            response = JSONResponse({"detail": "Service unavailable"}, 503)
        logging.getLogger("uvicorn.error").info(
            json.dumps({"event": "request", "status": response.status_code})
        )
        response.headers["Cache-Control"] = "no-store"
        return response

    api.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_methods=["GET", "PUT", "POST", "PATCH"],
        allow_credentials=True,
        allow_headers=["Content-Type", "X-RetailTrace"],
    )

    api.include_router(public, prefix=settings.api_prefix)
    api.include_router(auth.router, prefix=settings.api_prefix)
    api.state.settings = settings
    api.include_router(
        management,
        prefix=settings.api_prefix,
        dependencies=[Depends(auth.manager_only)],
    )
    api.include_router(
        guided, prefix=settings.api_prefix, dependencies=[Depends(auth.authorize)]
    )
    api.include_router(
        planner, prefix=settings.api_prefix, dependencies=[Depends(auth.authorize)]
    )
    api.state.reference_date = settings.historical_reference_date
    api.include_router(
        priorities, prefix=settings.api_prefix, dependencies=[Depends(auth.authorize)]
    )
    api.include_router(
        router, prefix=settings.api_prefix, dependencies=[Depends(auth.authorize)]
    )
    return api


def factory():
    return create_app(Settings())
