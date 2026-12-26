"""Historical prioritization. No I/O or wall clock dependencies."""

from calendar import monthrange
from collections import defaultdict
from datetime import date, timedelta
from decimal import ROUND_HALF_UP
from decimal import Decimal as D
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

Category = Literal["recovery", "coverage"]
Band = Literal["High", "Medium", "Low", "Review"]


class Policy(BaseModel):
    model_config = ConfigDict(
        frozen=True, strict=True, extra="forbid", validate_default=True
    )
    version: str = Field(default="3.0", min_length=1)
    loss: int = Field(default=50, gt=0)
    recovery_age: int = Field(default=30, gt=0)
    coverage_age: int = Field(default=80, gt=0)
    potential: int = Field(default=20, gt=0)
    cap: int = Field(default=2108080, gt=0)
    recovery_days: int = Field(default=30, gt=0)
    coverage_days: int = Field(default=60, gt=0)
    medium: int = 45
    high: int = 75

    @model_validator(mode="after")
    def validate_policy(self) -> Self:
        if (
            self.loss + self.recovery_age + self.potential != 100
            or self.coverage_age + self.potential != 100
        ):
            raise ValueError("Each category requires 100 points")
        if not 0 < self.medium < self.high <= 100:
            raise ValueError("Invalid thresholds")
        return self


POLICY = Policy()


class Period(BaseModel):
    month: date
    units: int
    value: D


class Comparison(BaseModel):
    month: date
    previous_month: date
    latest_observed: date | None
    current: Period | None
    previous: Period | None
    status: str
    change: D | None
    percent: D | None
    observed_months: int
    prior_months: int
    prior_average: D | None


class Activity(BaseModel):
    count: int = Field(ge=0)
    last: date | None
    days: int | None
    trailing_30_days: int = Field(ge=0)
    no_recorded_visits: bool


class Factor(BaseModel):
    name: str
    weight: int
    normalized: D
    points: D


class Identity(BaseModel):
    outlet_code: str
    outlet_name: str | None
    type: str
    reporting_town: str
    candidate: str | None
    assignment: Literal["Inferred", "Ambiguous", "Unassigned"]


class Recommendation(Identity):
    reference_date: date
    policy_version: str
    category: Category
    score: D | None
    priority: Band
    rank: int | None = None
    billing: Comparison
    visits: Activity
    factors: list[Factor]
    missing_evidence: list[str]
    evidence_present: int
    evidence_total: Literal[4] = 4
    reasons: list[str]
    focus: str


def rounded(x):
    return x.quantize(D("0.01"), rounding=ROUND_HALF_UP)


def compare(periods: list[Period], as_of: date) -> Comparison:
    month = as_of.replace(day=1)
    previous = (month - timedelta(days=1)).replace(day=1)
    by_month = {}
    for item in periods:
        if item.month > month or (
            item.month == month and as_of.day < monthrange(as_of.year, as_of.month)[1]
        ):
            continue
        if item.month.day != 1 or item.month in by_month:
            raise ValueError("Invalid billing period")
        by_month[item.month] = item
    cur, prev = by_month.get(month), by_month.get(previous)
    history = [p.value for k, p in by_month.items() if k < month]
    delta = pct = None
    if any(p.value < 0 or p.units < 0 for p in by_month.values()):
        status = "unsupported"
    elif not cur or not prev:
        status = (
            "both_missing"
            if not cur and not prev
            else ("current_missing" if not cur else "previous_missing")
        )
    else:
        delta = cur.value - prev.value
        if not prev.value:
            status = "zero_baseline"
        else:
            pct = rounded(100 * delta / prev.value)
            status = "decline" if delta < 0 else ("growth" if delta > 0 else "flat")
    return Comparison(
        month=month,
        previous_month=previous,
        latest_observed=max(by_month, default=None),
        current=cur,
        previous=prev,
        status=status,
        change=delta,
        percent=pct,
        observed_months=len(by_month),
        prior_months=len(history),
        prior_average=sum(history) / len(history)
        if history and status != "unsupported"
        else None,
    )


def activity(as_of: date, count: int, last: date | None, recent: int) -> Activity:
    if (count == 0 and last is not None) or (last and last > as_of) or recent > count:
        raise ValueError("Inconsistent historical visits")
    return Activity(
        count=count,
        last=last,
        days=(as_of - last).days if last else None,
        trailing_30_days=recent,
        no_recorded_visits=count == 0,
    )


def recommend(
    identity: Identity,
    periods: list[Period],
    visits: Activity,
    as_of: date,
    policy: Policy = POLICY,
) -> Recommendation:
    bill = compare(periods, as_of)
    missing = [
        name
        for name, value in (
            ("current_month", bill.current),
            ("previous_month", bill.previous),
            ("prior_average", bill.prior_average),
            ("last_visit", visits.last),
        )
        if value is None
    ]
    reasons = []
    if identity.assignment != "Inferred":
        reasons.append("Confirm territory responsibility before planning a visit.")
    zero = bill.current is not None and bill.current.value == 0
    recovery = bill.status == "decline" or (zero and bool(bill.prior_average))
    category = "recovery" if recovery else "coverage"
    raw = []
    if bill.status == "unsupported":
        reasons.append("Check negative billing or unit adjustments before comparing.")
    elif zero:
        reasons.append("Current billing explicitly records zero.")
    elif bill.percent is not None:
        reasons.append(f"Billing changed by {bill.percent:+.2f}% from the prior month.")
    if bill.status == "zero_baseline":
        reasons.append("Previous billing was zero. Percentage change is undefined.")
    if not bill.observed_months:
        reasons.append("No billing records in the historical extract.")
    elif not bill.current or not bill.previous:
        absent = [
            str(m)[:7]
            for m, p in [
                (bill.month, bill.current),
                (bill.previous_month, bill.previous),
            ]
            if p is None
        ]
        reasons.append("Billing unavailable for " + ", ".join(absent) + ".")
    if recovery:
        loss = D(1) if zero else -bill.change / bill.previous.value
        raw.append(("explicit_zero" if zero else "decline", policy.loss, loss))
    if visits.days is not None:
        days = policy.recovery_days if recovery else policy.coverage_days
        age = min(D(1), D(visits.days) / days)
        reasons.append(
            f"Last recorded visit {visits.days} days before the {as_of} snapshot."
        )
    elif visits.no_recorded_visits:
        age = D(1)
        reasons.append("No recorded visit in the extract. Confirm coverage.")
    else:
        age = None
        reasons.append("Visit date unavailable. Check the visit log.")
    if age is not None:
        raw.append(
            ("recency", policy.recovery_age if recovery else policy.coverage_age, age)
        )
    if bill.prior_average is not None:
        raw.append(
            ("potential", policy.potential, min(D(1), bill.prior_average / policy.cap))
        )
        reasons.append(
            f"Prior average {rounded(bill.prior_average):,.2f} over {bill.prior_months} observed months."
        )
    else:
        reasons.append("No usable prior average for potential.")
    focus = (
        "Check the zero entry and ask about next order requirements."
        if zero
        else "Ask what changed in demand and what support would help."
        if recovery
        else "Confirm recent billing and ask about current demand."
        if not bill.current or not bill.previous
        else "Review coverage and confirm next order needs."
    )
    if bill.status == "unsupported" or age is None:
        raw = []
        focus = "Resolve incomplete or unsupported records before prioritizing."
    total = sum(w for _, w, _ in raw)
    factors = []
    running = D(0)
    for name, weight, value in raw:
        before = rounded(running)
        running += 100 * weight * value / total
        factors.append(
            Factor(
                name=name,
                weight=weight,
                normalized=value,
                points=rounded(running) - before,
            )
        )
    score = rounded(running) if raw else None
    label = (
        "Review"
        if score is None
        else "High"
        if score >= policy.high
        else "Medium"
        if score >= policy.medium
        else "Low"
    )
    return Recommendation(
        **identity.model_dump(include=set(Identity.model_fields)),
        reference_date=as_of,
        policy_version=policy.version,
        category=category,
        score=score,
        priority=label,
        billing=bill,
        visits=visits,
        factors=factors,
        missing_evidence=missing,
        evidence_present=4 - len(missing),
        reasons=reasons,
        focus=focus,
    )


def rank(rows: list[Recommendation]) -> list[Recommendation]:
    counts = defaultdict(int)

    def key(r):
        return (
            r.candidate or "",
            r.category != "recovery",
            r.score is None,
            -(r.score or 0),
            not r.visits.no_recorded_visits,
            -(r.visits.days or 0),
            r.outlet_code,
        )

    result = []
    for r in sorted(rows, key=key):
        group = (r.candidate, r.category)
        counts[group] += 1
        result.append(
            r.model_copy(
                update={
                    "rank": counts[group]
                    if r.candidate and r.score is not None
                    else None
                }
            )
        )
    return result
