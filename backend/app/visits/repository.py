from datetime import date
from uuid import uuid4

from sqlalchemy import func, select

from ..directory import o
from ..planning.repository import scope
from ..planning.schema import items, plans
from .schema import actions, s, sessions


def coordinates(db):
    return {
        k: (float(x), float(y))
        for k, x, y in db.execute(
            select(o.outlet_code, o.latitude, o.longitude).where(
                o.latitude.is_not(None), o.longitude.is_not(None)
            )
        )
    }


def linked(db, row, finish=False):
    if not row["week"]:
        return
    key = row["bdm_code"], row["week"]
    target = scope(plans, *key)
    db.execute(select(plans.c.week).where(target).with_for_update())
    status = db.scalar(
        select(items.c.status)
        .where(scope(items, *key), items.c.outlet_code == row["outlet_code"])
        .with_for_update()
    )
    if status not in ("planned", "rescheduled"):
        raise ValueError("Choose an active saved stop.")
    if finish:
        db.execute(
            plans.update()
            .where(target)
            .values(revision=plans.c.revision + 1, updated_at=func.now())
        )


def fetch(db, key, bdm, lock=False):
    stmt = select(sessions).where(s.id == key, s.bdm_code == bdm)
    row = db.execute(stmt.with_for_update() if lock else stmt).mappings().first()
    if not row:
        raise LookupError
    return dict(row)


def store(db, row, values):
    if values["status"] == "completed":
        linked(db, row, True)
        for task in values["draft"]["tasks"]:
            db.execute(
                actions.insert().values(
                    id=uuid4(),
                    session_id=row["id"],
                    status="open",
                    description=task["description"],
                    due=date.fromisoformat(task["due"]),
                )
            )
    db.execute(sessions.update().where(s.id == row["id"]).values(**values))


def tasks(db, bdm, key=None):
    a = actions.c
    query = (
        select(actions, s.outlet_code, s.demo, s.bdm_code)
        .join_from(actions, sessions)
        .where(s.bdm_code == bdm if bdm is not None else True)
    )
    if key:
        query = query.where(a.session_id == key)
    return db.execute(query.order_by(a.due, a.created_at, a.id)).mappings().all()


def close(db, key, body):
    a = actions.c
    with db.begin():
        updated = db.scalar(
            actions.update()
            .where(
                a.id == key,
                a.status == "open",
                a.session_id.in_(select(s.id).where(s.bdm_code == body.bdm_code)),
            )
            .values(status=body.status, closed_at=func.now())
            .returning(a.id)
        )
        if not updated:
            raise LookupError
        return {"status": body.status}
