from datetime import date
from typing import Annotated, Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    model_validator,
)


class Input(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, allow_inf_nan=False
    )


Bdm = Annotated[str, Field(pattern="^BDM[0-9]{3}$")]
Outlet = Annotated[str, Field(pattern="^OA[0-9]{4}$")]
Note = Annotated[str, Field(max_length=500, pattern=r"^[^\x00-\x08\x0b-\x1f\x7f]*$")]


class Start(Input):
    bdm_code: Bdm
    outlet_code: Outlet
    demo: StrictBool
    week: date | None = None
    acknowledge: StrictBool = False


class Location(Input):
    outcome: Literal[
        "device",
        "denied",
        "timeout",
        "unsupported",
        "insecure",
        "unavailable",
        "simulated",
    ]
    latitude: float | None = Field(None, ge=-90, le=90, strict=True)
    longitude: float | None = Field(None, ge=-180, le=180, strict=True)
    accuracy: float | None = Field(None, gt=0, le=1000000, strict=True)
    captured_at: AwareDatetime | None = None

    @model_validator(mode="after")
    def consistent(self):
        if any(
            (v is not None) != (self.outcome == "device")
            for v in (self.latitude, self.longitude, self.accuracy, self.captured_at)
        ):
            raise ValueError("Incomplete location")
        return self


class Task(Input):
    description: Note = Field(min_length=1)
    due: date


class Answer(Input):
    outcome: Literal[
        "Discussed",
        "Not discussed",
        "Unknown",
        "Not applicable",
        "Support requested",
        "Commitment reported",
        "Issue reported",
        "No update",
        "Order interest",
        "Requirements reported",
    ]
    notes: Note = ""


class Draft(Input):
    answers: dict[
        Literal["performance", "blockers", "support", "collections", "order"], Answer
    ] = Field(default_factory=dict)
    tasks: list[Task] = Field(default_factory=list, max_length=10)
    reason: Note = ""

    @model_validator(mode="after")
    def valid(self):
        special = {
            "support": {"Support requested"},
            "collections": {"Commitment reported", "Issue reported", "No update"},
            "order": {"Order interest", "Requirements reported"},
        }
        for key, a in self.answers.items():
            if a.outcome not in {
                "Discussed",
                "Not discussed",
                "Unknown",
                "Not applicable",
            } | special.get(key, set()):
                raise ValueError("Wrong topic")
            if (
                a.outcome
                not in {"Not discussed", "Unknown", "Not applicable", "No update"}
                and not a.notes
            ):
                raise ValueError("Add discussion details")
        return self


class Change(Input):
    bdm_code: Bdm
    revision: StrictInt = Field(ge=1)
    action: Literal["save", "complete", "abandon"]
    draft: Draft
    landmark_text: str = Field("", max_length=250, pattern=r"^[^\x00-\x1f\x7f]*$")
    location_description: Note = ""
    location: Location | None = None
    code: str = Field("", max_length=100, pattern=r"^[A-Za-z0-9-]*$")


class Close(Input):
    bdm_code: Bdm
    status: Literal["completed", "cancelled"]
