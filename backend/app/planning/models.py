from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt, computed_field


class Stop(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    outlet_code: str = Field(pattern="^OA[0-9]{4}$")
    day: date
    source: Literal["manual", "recovery", "coverage"]
    note: str = Field(default="", max_length=500)


class Edit(Stop):
    cancel: StrictBool = False
    reason: str = Field(default="", max_length=250)


class Save(BaseModel):
    model_config = ConfigDict(extra="forbid")
    revision: StrictInt = Field(ge=0, le=2147483646)
    capacity: StrictInt = Field(gt=0, le=2147483647)
    items: list[Edit]
    confirm: StrictBool
    acknowledge_ambiguous: StrictBool = False
    allow_overflow: StrictBool = False


class SavedStop(Stop):
    completion: Literal["field", "demo"] | None = None
    status: Literal["planned", "rescheduled", "cancelled"]
    history: list[dict[str, str]]


class Plan(BaseModel):
    bdm_code: str
    week: date
    capacity: int
    revision: int
    updated_at: datetime | None = None
    items: list[SavedStop]

    @computed_field
    @property
    def planned(self) -> int:
        return sum(x.status != "cancelled" for x in self.items)

    @computed_field
    @property
    def remaining(self) -> int:
        return self.capacity - self.planned
