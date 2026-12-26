"""Compose historical profile data from one read-only recommendation snapshot."""

from datetime import date, time, timedelta
from decimal import Decimal

from pydantic import BaseModel, Field

from .domain.preparation import Preparation, prepare
from .domain.priority import Recommendation
from .priority_repository import snapshot, timeline
from .priority_service import calculate


class Month(BaseModel):
    month: date
    value: Decimal | None
    units: int | None


class History(BaseModel):
    visit_id: str
    bdm_code: str
    visit_date: date
    check_in: time | None
    duration_mins: int | None
    purpose: str | None
    remarks: str | None


class Profile(BaseModel):
    recommendation: Recommendation
    town: str
    status: str | None
    credit_days: str | None
    registered_location: bool
    months: list[Month] = Field(min_length=6, max_length=6)
    timeline: list[History]
    preparation: Preparation
    gaps: list[str]


def calendar(periods, code, comparison):
    observed = {r["month"]: r for r in periods if r["outlet_code"] == code}
    month = comparison.month
    result = []
    for _ in range(6):
        row = observed.get(month, {})
        if month == comparison.month and comparison.current is None:
            row = {}
        result.append(
            Month(month=month, value=row.get("value"), units=row.get("units"))
        )
        month = (month - timedelta(days=1)).replace(day=1)
    return result[::-1]


def profile(db, code, day):
    data = snapshot(db, day, outlet=code)
    if not data[0]:
        return None
    identity = next(x for x in data[0] if x["outlet_code"] == code)
    rec = next(r for r in calculate(data, day) if r.outlet_code == code)
    return assemble(identity, rec, data[1], timeline(db, code, day))


def assemble(identity, rec, periods, events):
    months = calendar(periods, rec.outlet_code, rec.billing)
    visits = [History.model_validate(v) for v in events]
    gaps = []
    if not (rec.outlet_name or "").strip():
        gaps.append("Outlet name unavailable")
    if not identity["registered_location"]:
        gaps.append("No complete registered coordinates")
    missing = sum(m.value is None for m in months)
    if missing:
        gaps.append(f"{missing} of 6 billing months unavailable")
    if not visits:
        gaps.append("No visits in the historical extract")
    elif any(
        any(
            value is None
            for value in (v.check_in, v.duration_mins, v.purpose, v.remarks)
        )
        for v in visits
    ):
        gaps.append("Some visit details were not recorded")
    return Profile(
        recommendation=rec,
        town=identity["town"],
        status=identity["status"],
        credit_days=identity["credit_days"],
        registered_location=identity["registered_location"],
        months=months,
        timeline=visits,
        preparation=prepare(rec),
        gaps=gaps,
    )
