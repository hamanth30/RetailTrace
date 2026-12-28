from datetime import date
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing_extensions import TypedDict

from ..domain.priority import Band, Category
from ..visits.models import Answer, Bdm, Outlet


class Filters(BaseModel):
    model_config = ConfigDict(extra="forbid")
    view: Literal["overview", "activity", "evidence", "insights", "followups"] = (
        "overview"
    )
    bdm: Bdm | None = None
    territory: str | None = Field(None, min_length=1, max_length=80)
    kind: str | None = Field(None, min_length=1, max_length=80)
    start: date | None = None
    end: date | None = None
    week: date | None = None
    mode: Literal["field", "demo"] = "field"
    status: Literal["active", "completed", "abandoned"] | None = None
    evidence: (
        Literal[
            "review",
            "Multiple signals",
            "Conflicting evidence",
            "Incomplete evidence",
            "Demonstration signals",
            "Demonstration incomplete",
            "Demonstration conflict",
        ]
        | None
    ) = None
    linkage: Literal["planned", "unplanned"] | None = None
    task: Literal["open", "completed", "cancelled", "overdue"] | None = None
    due: date | None = None
    category: Category | None = None
    band: Band | None = None
    coverage: Literal["scheduled", "completed", "unaddressed"] | None = None
    outlet: Outlet | None = None
    session: UUID | None = None
    topic: (
        Literal["performance", "blockers", "support", "collections", "order"] | None
    ) = None
    outcome: Answer.model_fields["outcome"].annotation | None = None
    offset: int = Field(0, ge=0, le=1000000)
    limit: int = Field(10, ge=1, le=100)

    @model_validator(mode="after")
    def valid(self):
        if self.start and self.end and self.start > self.end:
            raise ValueError("Reversed range")
        if self.outcome and not self.topic:
            raise ValueError("Choose topic")
        return self


class Monthly(TypedDict):
    month: date
    recorded: int
    missing: int
    positive: int
    zero: int
    units: int | None
    value: Decimal | None


class Breakdown(Monthly):
    group: str
    name: str
    outlets: int


class Coverage(TypedDict):
    category: Category
    band: Band
    count: int
    scheduled: int
    completed: int
    unaddressed: int


class Manager(TypedDict):
    bdm_code: str
    territory: str
    name: str
    candidates: int
    ambiguous: int
    historical: int
    unique: int
    high: int
    covered: int
    activity: dict[str, int]


class Report(BaseModel):
    reference: date
    today: date
    types: list[str]
    weeks: list[date]
    history: dict[str, int]
    months: list[Monthly]
    breakdown: list[Breakdown]
    activity: dict[str, int]
    managers: list[Manager]
    priorities: list[Coverage]
    outcomes: list[dict]
    records: list[dict]
    total: int
