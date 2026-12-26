from sqlalchemy import func, select

from ..directory import b, directory_query, t
from .models import Plan, SavedStop
from .rules import Conflict
from .schema import items, plans


def scope(table, code, week):
    return (table.c.bdm_code == code) & (table.c.week == week)


def read(db, code, week, capacity):
    if db.scalar(select(b.bdm_code).where(b.bdm_code == code)) is None:
        raise LookupError
    header = (
        db.execute(select(plans).where(scope(plans, code, week))).mappings().first()
    )
    if not header:
        return Plan(bdm_code=code, week=week, capacity=capacity, revision=0, items=[])
    rows = db.execute(
        select(items).where(scope(items, code, week)).order_by(items.c.position)
    ).mappings()
    return Plan(
        **header,
        items=[SavedStop(**{k: r[k] for k in SavedStop.model_fields}) for r in rows],
    )


def eligible(db, code, day):
    return {
        r.outlet_code: r.assignment
        for r in db.execute(directory_query(day).where(t.n == 1, t.candidate == code))
    }


def store(db, old, plan):
    code, week = plan.bdm_code, plan.week
    values = {"capacity": plan.capacity, "revision": plan.revision}
    if old.revision:
        stmt = (
            plans.update()
            .where(scope(plans, code, week), plans.c.revision == old.revision)
            .values(**values, updated_at=func.now())
        )
    else:
        stmt = plans.insert().values(bdm_code=code, week=week, **values)
    stamp = db.scalar(stmt.returning(plans.c.updated_at))
    if not stamp:
        raise Conflict("This plan changed. Reload before editing.")
    existing = {r.outlet_code for r in old.items}
    for index, stop in enumerate(plan.items, 1):
        values = stop.model_dump(exclude={"outlet_code"})
        if stop.outlet_code in existing:
            stmt = items.update().where(
                scope(items, code, week), items.c.outlet_code == stop.outlet_code
            )
        else:
            stmt = items.insert().values(
                bdm_code=code, week=week, outlet_code=stop.outlet_code
            )
        db.execute(stmt.values(**values, position=index))
    return plan.model_copy(update={"updated_at": stamp})
