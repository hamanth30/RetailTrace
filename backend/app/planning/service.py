from sqlalchemy import text

from . import repository as repo
from .rules import prepare, validate_week


def execute(db, code, week, settings, edit=None):
    validate_week(week, settings.week_start)
    with db.begin():
        db.execute(
            text(
                "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ"
                + (", READ ONLY" if edit is None else "")
            )
        )
        current = repo.read(db, code, week, settings.weekly_capacity)
        if edit is None:
            return current
        valid = repo.eligible(db, code, settings.historical_reference_date)
        return repo.store(db, current, prepare(current, edit, valid))
