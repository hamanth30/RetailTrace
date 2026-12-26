from datetime import timedelta

from sqlalchemy import func, select, text

from .directory import b, directory_query, t, v
from .schema_v1 import billing


def snapshot(db, day, code=None):
    db.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"))
    query = directory_query(day)
    if code is not None:
        if db.scalar(select(b.bdm_code).where(b.bdm_code == code)) is None:
            return None
        query = query.where(t.n == 1, t.candidate == code)
    identities = db.execute(query).mappings().all()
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
