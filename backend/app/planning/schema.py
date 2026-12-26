"""Frozen revision 0002. Reference the original tables without extending revision 0001."""

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    MetaData,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy import Column as C
from sqlalchemy.dialects.postgresql import JSONB

from ..schema_v1 import bdms, outlets

metadata = MetaData()
bdms.to_metadata(metadata)
outlets.to_metadata(metadata)

plans = Table(
    "beat_plans",
    metadata,
    C("bdm_code", Text, ForeignKey("bdms.bdm_code"), primary_key=True),
    C("week", Date, primary_key=True),
    C("capacity", Integer, nullable=False),
    C("revision", Integer, nullable=False),
    C("created_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
    C("updated_at", DateTime(timezone=True), server_default=func.now(), nullable=False),
    CheckConstraint("capacity > 0 AND revision > 0"),
)

items = Table(
    "beat_plan_items",
    metadata,
    C("bdm_code", Text, primary_key=True),
    C("week", Date, primary_key=True),
    C(
        "outlet_code",
        Text,
        ForeignKey("outlets.outlet_code"),
        primary_key=True,
        index=True,
    ),
    C("day", Date, nullable=False),
    C("position", Integer, nullable=False),
    C("status", Text, nullable=False),
    C("source", Text, nullable=False),
    C("note", Text, nullable=False),
    C("history", JSONB, nullable=False),
    ForeignKeyConstraint(
        ["bdm_code", "week"], ["beat_plans.bdm_code", "beat_plans.week"]
    ),
    UniqueConstraint(
        "bdm_code", "week", "position", deferrable=True, initially="DEFERRED"
    ),
    CheckConstraint("day BETWEEN week AND week + 6 AND position > 0"),
    CheckConstraint("status IN ('planned','rescheduled','cancelled')"),
    CheckConstraint("source IN ('manual','recovery','coverage')"),
    CheckConstraint("length(note)<=500 AND jsonb_typeof(history)='array'"),
)
