from collections import defaultdict

from sqlalchemy import and_, func, select

from ..directory import b, directory_query, t
from ..visits.schema import s, sessions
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
    return hydrate(db, code, [header])[0]


def hydrate(db, code, headers):
    if not headers:
        return []
    grouped = defaultdict(list)
    weeks = [h["week"] for h in headers]
    rows = db.execute(
        select(items, s.demo)
        .outerjoin(
            sessions,
            and_(
                s.bdm_code == items.c.bdm_code,
                s.week == items.c.week,
                s.outlet_code == items.c.outlet_code,
                s.status == "completed",
            ),
        )
        .where(items.c.bdm_code == code if code else True, items.c.week.in_(weeks))
        .order_by(items.c.week.desc(), items.c.position)
    ).mappings()
    for r in rows:
        grouped[code or r["bdm_code"], r["week"]].append(
            SavedStop(
                **{k: r[k] for k in SavedStop.model_fields if k != "completion"},
                completion=None
                if r["demo"] is None
                else "demo"
                if r["demo"]
                else "field",
            )
        )
    return [Plan(**h, items=grouped[code or h["bdm_code"], h["week"]]) for h in headers]


def saved_weeks(db, code, page):
    if db.scalar(select(b.bdm_code).where(b.bdm_code == code)) is None:
        raise LookupError
    headers = page.fetch(
        db, select(plans).where(plans.c.bdm_code == code).order_by(plans.c.week.desc())
    )
    return hydrate(db, code, headers)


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
        values = stop.model_dump(exclude={"outlet_code", "completion"})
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
