from collections import Counter
from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel

from .domain.priority import POLICY, Band, Category, Recommendation
from .intelligence import Profile, profile
from .params import DB, BCode, OCode, Paging
from .priority_service import recommendations

router = APIRouter(tags=["Historical recommendations"])


@router.get("/outlets/{outlet_code}/intelligence")
def intelligence(request: Request, outlet_code: OCode, db: DB) -> Profile:
    result = profile(db, outlet_code, request.app.state.reference_date)
    if result is None:
        raise HTTPException(404, "Outlet unavailable")
    return result


class Summary(BaseModel):
    reference_date: date
    policy_version: str
    total: int
    ambiguous: int
    categories: dict[Category, dict[Band, int]]


def selected(
    request: Request,
    bdm_code: BCode,
    db: DB,
    assignment: Literal["Inferred", "Ambiguous", "Unassigned"] | None = None,
    q: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
    category: Category | None = None,
    priority: Band | None = None,
    town: Annotated[str | None, Query(min_length=1, max_length=80)] = None,
    outlet_type: Annotated[str | None, Query(min_length=1, max_length=80)] = None,
):
    rows = recommendations(db, request.app.state.reference_date, bdm_code)
    if rows is None:
        raise HTTPException(404, "BDM unavailable")
    return [
        r
        for r in rows
        if (not category or r.category == category)
        and (not assignment or r.assignment == assignment)
        and (
            not q
            or q.casefold() in r.outlet_code.casefold()
            or q.casefold() in (r.outlet_name or "").casefold()
        )
        and (not priority or r.priority == priority)
        and (not town or r.reporting_town == town)
        and (not outlet_type or r.type == outlet_type)
    ]


Selection = Annotated[list[Recommendation], Depends(selected)]


@router.get("/bdms/{bdm_code}/recommendations")
def listing(rows: Selection, page: Paging) -> list[Recommendation]:
    return rows[page.offset : page.offset + page.limit]


@router.get("/bdms/{bdm_code}/recommendations/summary")
def summary(request: Request, rows: Selection) -> Summary:
    counts = Counter((r.category, r.priority) for r in rows)
    return Summary(
        reference_date=request.app.state.reference_date,
        policy_version=POLICY.version,
        total=len(rows),
        ambiguous=sum(r.assignment == "Ambiguous" for r in rows),
        categories={
            cat: {
                band: counts[cat, band] for band in ("High", "Medium", "Low", "Review")
            }
            for cat in ("recovery", "coverage")
        },
    )


@router.get("/outlets/{outlet_code}/priority")
def detail(request: Request, outlet_code: OCode, db: DB) -> Recommendation:
    for row in recommendations(db, request.app.state.reference_date):
        if row.outlet_code == outlet_code:
            return row
    raise HTTPException(404, "Outlet unavailable")
