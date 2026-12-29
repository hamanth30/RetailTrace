from uuid import UUID

from fastapi import APIRouter, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.exc import DBAPIError

from ..auth import acting
from ..params import DB, BCode
from ..planning.rules import Conflict
from . import repository, service
from .models import Bdm, Change, Close, Outlet, Start
from .schema import s

router = APIRouter(tags=["Guided visits"])


def execute(fn, *args):
    try:
        return fn(*args)
    except Conflict as e:
        raise HTTPException(409, str(e)) from None
    except LookupError:
        raise HTTPException(404, "Record unavailable") from None
    except ValueError as e:
        raise HTTPException(422, str(e)) from None
    except DBAPIError as e:
        if getattr(e.orig, "sqlstate", None) in ("23505", "40001", "40P01"):
            raise HTTPException(
                409, "Visit or plan changed. Reload and resume."
            ) from None
        raise


@router.post("/visits", status_code=201)
def start(request: Request, db: DB, body: Start):
    return execute(service.start, db, request.app.state.settings, acting(request, body))


@router.get("/visits/{key}")
def detail(db: DB, key: UUID, bdm_code: Bdm):
    row = execute(repository.fetch, db, key, bdm_code)
    return dict(service.public(row), followups=repository.tasks(db, bdm_code, key))


@router.put("/visits/{key}")
def update(request: Request, db: DB, key: UUID, body: Change):
    return execute(
        service.update, db, request.app.state.settings, key, acting(request, body)
    )


@router.get("/bdms/{bdm_code}/visits")
def history(db: DB, bdm_code: BCode, outlet: Outlet | None = None):
    stmt = select(
        s.id,
        s.outlet_code,
        s.week,
        s.status,
        s.demo,
        s.started_at,
        s.ended_at,
        s.classification,
    ).where(s.bdm_code == bdm_code)
    if outlet:
        stmt = stmt.where(s.outlet_code == outlet)
    return db.execute(stmt.order_by(s.started_at.desc(), s.id)).mappings().all()


@router.get("/bdms/{bdm_code}/followups")
def tasks(db: DB, bdm_code: BCode):
    return repository.tasks(db, bdm_code)


@router.patch("/followups/{key}")
def close(request: Request, db: DB, key: UUID, body: Close):
    return execute(repository.close, db, key, acting(request, body))
