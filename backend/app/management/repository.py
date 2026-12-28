from sqlalchemy import func, select

from ..directory import staff, v
from ..planning.repository import hydrate
from ..planning.schema import plans
from ..priority_repository import snapshot
from ..priority_service import calculate
from ..visits.repository import tasks
from ..visits.schema import s, sessions


def load(db, day):
    # snapshot establishes a read-only repeatable-read transaction.
    rows = snapshot(db, day)
    logs = db.execute(
        select(v.bdm_code, v.outlet_code, func.count())
        .where(v.visit_date <= day)
        .group_by(v.bdm_code, v.outlet_code)
    ).all()
    headers = (
        db.execute(select(plans).order_by(plans.c.week.desc(), plans.c.bdm_code))
        .mappings()
        .all()
    )
    return (
        calculate(rows, day),
        rows[1],
        logs,
        db.execute(staff).mappings().all(),
        hydrate(db, None, headers),
        db.execute(select(sessions).order_by(s.started_at.desc(), s.id))
        .mappings()
        .all(),
        tasks(db, None),
    )
