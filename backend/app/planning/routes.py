from datetime import date, datetime
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Request
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from ..params import DB, BCode, Paging
from .models import Plan, Save
from .repository import saved_weeks
from .rules import Conflict, RuleError
from .service import execute

router = APIRouter(tags=["Weekly planning"])
path = "/bdms/{bdm_code}/beat-plans/{week}"


def run(request, db, code, week, edit=None):
    try:
        return execute(db, code, week, request.app.state.settings, edit)
    except LookupError:
        raise HTTPException(404, "BDM unavailable") from None
    except Conflict as e:
        raise HTTPException(409, str(e)) from None
    except RuleError as e:
        raise HTTPException(422, str(e)) from None
    except DBAPIError as e:
        if getattr(e.orig, "sqlstate", None) in {"23505", "40001", "40P01"}:
            raise HTTPException(
                409, "Conflicting save. Reload the latest plan."
            ) from None
        raise


@router.get("/planning-settings")
def config(request: Request):
    settings = request.app.state.settings
    return {
        "today": datetime.now(ZoneInfo(settings.business_timezone)).date(),
        "week_start": settings.week_start,
        "capacity": settings.weekly_capacity,
    }


@router.get("/bdms/{bdm_code}/beat-plans")
def list_plans(db: DB, bdm_code: BCode, page: Paging) -> list[Plan]:
    try:
        with db.begin():
            db.execute(
                text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            )
            return saved_weeks(db, bdm_code, page)
    except LookupError:
        raise HTTPException(404, "BDM unavailable") from None


@router.get(path)
def retrieve(request: Request, db: DB, bdm_code: BCode, week: date) -> Plan:
    return run(request, db, bdm_code, week)


@router.put(path)
def save(request: Request, db: DB, bdm_code: BCode, week: date, edit: Save) -> Plan:
    origin = request.headers.get("origin")
    if (
        origin
        and origin not in request.app.state.settings.cors_origins
        and origin != str(request.base_url).rstrip("/")
    ):
        raise HTTPException(403, "Origin not allowed")
    return run(request, db, bdm_code, week, edit)
