from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request

from ..params import DB
from ..planning.routes import config
from . import repository
from .models import Filters, Report
from .service import report

router = APIRouter(tags=["Management"])


@router.get("/management/overview")
def overview(request: Request, db: DB, filters: Annotated[Filters, Query()]) -> Report:
    day = request.app.state.reference_date
    settings = config(request)
    if filters.week and filters.week.weekday() != settings["week_start"]:
        raise HTTPException(422, "Select a planning week start.")
    with db.begin():
        return report(filters, day, settings["today"], *repository.load(db, day))
