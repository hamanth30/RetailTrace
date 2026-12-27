from datetime import timedelta

from sqlalchemy import func, select, text

from .directory import b, directory_query, o, t, v
from .schema_v1 import billing


def snapshot(db, day, code=None, *, outlet=None, writable=False):
    db.execute(
        text(
            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ"
            + ("" if writable else ", READ ONLY")
        )
    )
    query = directory_query(day)
    if outlet is not None:
        # All candidates for a BDM share its unique reporting town.
        town = (
            select(o.reporting_town)
            .where(o.outlet_code == outlet)
            .correlate(None)
            .scalar_subquery()
        )
        query = query.where(o.reporting_town == town).add_columns(
            o.town,
            o.status,
            o.credit_days,
            (o.latitude.is_not(None) & o.longitude.is_not(None)).label(
                "registered_location"
            ),
        )
    if code is not None:
        if db.scalar(select(b.bdm_code).where(b.bdm_code == code)) is None:
            return None
        query = query.where(t.n == 1, t.candidate == code)
    identities = db.execute(query).mappings().all()
    if not identities:
        return [], [], []
    keys = [r["outlet_code"] for r in identities]
    c = billing.c
    periods = (
        db.execute(select(billing).where(c.outlet_code.in_(keys), c.month <= day))
        .mappings()
        .all()
    )
    visits = db.execute(
        select(
            v.outlet_code,
            func.count(),
            func.max(v.visit_date),
            func.count().filter(v.visit_date >= day - timedelta(days=29)),
        )
        .where(v.outlet_code.in_(keys), v.visit_date <= day)
        .group_by(v.outlet_code)
    ).all()
    return identities, periods, visits


def timeline(db, code, day):
    return (
        db.execute(
            select(
                v.visit_id,
                v.bdm_code,
                v.visit_date,
                v.check_in,
                v.duration_mins,
                v.purpose,
                v.remarks,
            )
            .where(v.outlet_code == code, v.visit_date <= day)
            .order_by(
                v.visit_date.desc(), v.check_in.desc().nulls_last(), v.visit_id.desc()
            )
        )
        .mappings()
        .all()
    )
