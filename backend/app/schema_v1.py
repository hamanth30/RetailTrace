"""Frozen SQLAlchemy Core definitions for revision 0001."""

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    Numeric,
    Table,
    Text,
    Time,
)
from sqlalchemy import Column as C

metadata = MetaData()


def required(name, kind=Text):
    return C(name, kind, nullable=False)


bdms = Table(
    "bdms",
    metadata,
    C("bdm_code", Text, primary_key=True),
    required("name"),
    C("territory", Text, index=True, nullable=False),
    C("phone", Text),
    required("joined", Date),
)

outlets = Table(
    "outlets",
    metadata,
    C("outlet_code", Text, primary_key=True),
    C("outlet_name", Text),
    required("type"),
    required("town"),
    required("owner_name"),
    C("phone", Text),
    required("onboarded", Date),
    C("credit_days", Text),
    C("latitude", Numeric),
    C("longitude", Numeric),
    C("status", Text),
    C("reporting_town", Text, nullable=False, index=True),
    CheckConstraint("latitude BETWEEN -90 AND 90"),
    CheckConstraint("longitude BETWEEN -180 AND 180"),
)

billing = Table(
    "monthly_billing",
    metadata,
    C("outlet_code", Text, ForeignKey(outlets.c.outlet_code), primary_key=True),
    C("month", Date, primary_key=True),
    required("units", Integer),
    required("value", Numeric),
    CheckConstraint("extract(day from month) = 1"),
)

visits = Table(
    "historical_visits",
    metadata,
    C("visit_id", Text, primary_key=True),
    C("bdm_code", Text, ForeignKey(bdms.c.bdm_code), nullable=False, index=True),
    required("bdm_name"),
    C("outlet_code", Text, ForeignKey(outlets.c.outlet_code), nullable=False),
    C("outlet_name", Text),
    required("visit_date", Date),
    C("check_in", Time),
    C("duration_mins", Integer),
    C("purpose", Text),
    C("remarks", Text),
)
Index("ix_visit_outlet_date", visits.c.outlet_code, visits.c.visit_date)
