from datetime import UTC, datetime

from .models import Plan, SavedStop


class RuleError(ValueError):
    pass


class Conflict(RuleError):
    pass


def validate_week(week, start):
    if week.weekday() != start:
        raise RuleError("Select the configured first day of the week.")


def prepare(current, edit, eligible):
    if not edit.confirm:
        raise RuleError("Confirm the plan before saving.")
    if current.revision != edit.revision:
        raise Conflict("This plan changed. Reload it before editing.")
    old = {s.outlet_code: s for s in current.items}
    keys = [s.outlet_code for s in edit.items]
    if len(set(keys)) != len(keys):
        raise RuleError("Only one stop per outlet per week.")
    if not old.keys() <= set(keys):
        raise RuleError("Cancel saved visits instead of removing them.")
    if not keys:
        raise RuleError("Add an outlet before saving.")
    result = []
    for stop in edit.items:
        key = stop.outlet_code
        previous = old.get(key)
        if not 0 <= (stop.day - current.week).days < 7:
            raise RuleError("Visit dates must fall in this week.")
        if previous and previous.source != stop.source:
            raise RuleError("Selection source cannot change.")
        if previous and previous.completion:
            if stop.cancel or stop.day != previous.day or stop.note != previous.note:
                raise RuleError("Completed visits cannot be edited.")
            result.append(previous)
            continue
        if previous and previous.status == "cancelled":
            if (
                not stop.cancel
                or stop.day != previous.day
                or stop.note != previous.note
            ):
                raise RuleError("Cancelled visits cannot be edited.")
            result.append(previous)
            continue
        if stop.cancel and (not previous or previous.day != stop.day):
            raise RuleError("Cancel a saved stop on its saved date.")
        if not stop.cancel:
            if key not in eligible:
                raise RuleError("Outlet is outside this territory.")
            if eligible[key] == "Ambiguous" and not edit.acknowledge_ambiguous:
                raise RuleError("Acknowledge uncertain territory assignments.")
        status = previous.status if previous else "planned"
        history = list(previous.history) if previous else []
        if stop.cancel or (previous and previous.day != stop.day):
            if not stop.reason:
                raise RuleError("Enter a reason for each move or cancellation.")
            status = "cancelled" if stop.cancel else "rescheduled"
            history.append(
                {
                    "from": previous.day.isoformat(),
                    "to": stop.day.isoformat(),
                    "action": status,
                    "reason": stop.reason,
                    "at": datetime.now(UTC).isoformat(),
                }
            )
        result.append(
            SavedStop(
                **stop.model_dump(exclude={"cancel", "reason"}),
                history=history,
                status=status,
            )
        )
    plan = Plan(
        bdm_code=current.bdm_code,
        week=current.week,
        capacity=edit.capacity,
        revision=edit.revision + 1,
        items=sorted(result, key=lambda r: r.day),
    )
    if plan.remaining < 0 and not edit.allow_overflow:
        raise RuleError("Confirm the above-target visit count.")
    return plan
