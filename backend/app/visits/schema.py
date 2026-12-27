"""Frozen migration 0003."""

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    Uuid,
    func,
)
from sqlalchemy import CheckConstraint as Check
from sqlalchemy import Column as C
from sqlalchemy.dialects.postgresql import JSONB

from ..planning.schema import metadata as previous

metadata = MetaData()
for table in previous.sorted_tables:
    table.to_metadata(metadata)
stamp = DateTime(timezone=True)
sessions = Table(
    "visit_sessions",
    metadata,
    C("id", Uuid, primary_key=True),
    C("bdm_code", Text, ForeignKey("bdms.bdm_code"), nullable=False),
    C(
        "outlet_code",
        Text,
        ForeignKey("outlets.outlet_code"),
        nullable=False,
        index=True,
    ),
    C("week", Date),
    C("demo", Boolean, nullable=False),
    C("status", Text, nullable=False),
    C("revision", Integer, nullable=False),
    C("started_at", stamp, nullable=False, server_default=func.now()),
    C("ended_at", stamp),
    C("checklist", JSONB, nullable=False),
    C("draft", JSONB, nullable=False),
    C("location", JSONB),
    C("identity", JSONB),
    C("landmark_text", String(250)),
    C("location_description", String(500)),
    C("landmark_recorded_at", stamp),
    C("classification", Text, nullable=False),
    ForeignKeyConstraint(
        ["bdm_code", "week", "outlet_code"],
        [
            "beat_plan_items.bdm_code",
            "beat_plan_items.week",
            "beat_plan_items.outlet_code",
        ],
    ),
    Check("revision>0 AND status IN ('active','completed','abandoned')"),
    Check(
        "(status='active')=(ended_at IS NULL) AND (ended_at IS NULL OR ended_at>=started_at)"
    ),
    Check(
        "jsonb_array_length(checklist->'questions') BETWEEN 1 AND 5 AND jsonb_typeof(draft)='object'"
    ),
    Check(
        "(landmark_recorded_at IS NULL)=(landmark_text IS NULL AND location_description IS NULL)"
    ),
)
s = sessions.c
Index(
    "one_active_per_bdm", s.bdm_code, unique=True, postgresql_where=s.status == "active"
)
Index(
    "one_linked_visit",
    s.bdm_code,
    s.week,
    s.outlet_code,
    unique=True,
    postgresql_where=s.week.is_not(None) & (s.status != "abandoned"),
)
actions = Table(
    "followups",
    metadata,
    C("id", Uuid, primary_key=True),
    C("session_id", Uuid, ForeignKey("visit_sessions.id"), nullable=False, index=True),
    C("description", String(500), nullable=False),
    C("due", Date, nullable=False),
    C("status", Text, nullable=False),
    C("created_at", stamp, nullable=False, server_default=func.now()),
    C("closed_at", stamp),
    Check("length(trim(description))>0 AND status IN ('open','completed','cancelled')"),
    Check("(status='open')=(closed_at IS NULL)"),
)
