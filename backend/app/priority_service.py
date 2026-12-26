from collections import defaultdict

from .domain.priority import Identity, Period, activity, rank, recommend
from .priority_repository import snapshot


def calculate(data, day):
    identities, periods, visits = data
    bills = defaultdict(list)
    for row in periods:
        bills[row["outlet_code"]].append(Period.model_validate(row))
    logs = {
        key: activity(day, count, last, recent) for key, count, last, recent in visits
    }
    empty = activity(day, 0, None, 0)
    return rank(
        [
            recommend(
                Identity.model_validate(row),
                bills[row["outlet_code"]],
                logs.get(row["outlet_code"], empty),
                day,
            )
            for row in identities
        ]
    )


def recommendations(db, day, code=None):
    data = snapshot(db, day, code)
    return calculate(data, day) if data is not None else None
