from uuid import uuid4

from sqlalchemy import func, select

from ..domain.preparation import prepare
from ..planning.rules import Conflict
from ..priority_repository import snapshot
from ..priority_service import calculate
from . import repository as repo
from .evidence import classify, demo_code, identify, locate
from .models import Draft
from .schema import s, sessions


def public(row):
    result = dict(row)
    if row["location"]:
        result["location"] = {
            k: v
            for k, v in row["location"].items()
            if k not in ("latitude", "longitude")
        }
    if row["demo"] and row["status"] == "active":
        result["demo_code"] = demo_code(row["outlet_code"])
    if row.get("ended_at"):
        result["seconds"] = int((row["ended_at"] - row["started_at"]).total_seconds())
    return result


def eligible(rec, body):
    if not rec:
        raise LookupError
    if rec.candidate != body.bdm_code:
        raise ValueError("Select the candidate territory.")
    if rec.assignment != "Inferred" and not body.acknowledge:
        raise ValueError("Confirm responsibility for this outlet.")


def start(db, settings, body):
    with db.begin():
        day = settings.historical_reference_date
        data = snapshot(db, day, outlet=body.outlet_code, writable=True)
        rec = next(
            (r for r in calculate(data, day) if r.outlet_code == body.outlet_code), None
        )
        eligible(rec, body)
        if db.scalar(
            select(s.id).where(s.bdm_code == body.bdm_code, s.status == "active")
        ):
            raise Conflict("Resume or abandon your active visit first.")
        values = body.model_dump(exclude={"acknowledge"})
        repo.linked(db, values)
        row = (
            db.execute(
                sessions.insert()
                .values(
                    **values,
                    id=uuid4(),
                    status="active",
                    revision=1,
                    checklist=prepare(rec).model_dump(mode="json"),
                    draft=Draft().model_dump(),
                    classification=classify(body.demo, None, None),
                )
                .returning(sessions)
            )
            .mappings()
            .one()
        )
        return public(row)


def changes(row, body, settings, pins, now):
    if row["revision"] != body.revision or row["status"] != "active":
        raise Conflict("Visit changed. Reload before editing.")
    result = {"revision": body.revision + 1, "status": "active"}
    if body.action == "abandon":
        return dict(result, status="abandoned", ended_at=now)
    demo = row["demo"]
    key = row["outlet_code"]
    for k in ("landmark_text", "location_description"):
        result[k] = getattr(body, k) or None
    if any(result[k] != row[k] for k in ("landmark_text", "location_description")):
        result["landmark_recorded_at"] = (
            now if result["landmark_text"] or result["location_description"] else None
        )
    if body.location:
        result["location"] = dict(
            locate(
                body.location,
                demo,
                pins,
                key,
                settings.visit_radius,
                settings.visit_accuracy,
            ),
            received_at=now.isoformat(),
        )
    if body.code:
        result["identity"] = {
            "result": identify(key, body.code, demo, settings.outlet_tokens),
            "received_at": now.isoformat(),
        }
    merged = {**row, **result}
    state = classify(demo, merged["location"], merged["identity"])
    result.update(classification=state, draft=body.draft.model_dump(mode="json"))
    if body.action == "complete":
        if body.location or body.code:
            raise ValueError("Save evidence before review.")
        if set(body.draft.answers) != {q["id"] for q in row["checklist"]["questions"]}:
            raise ValueError("Answer each question or select Not discussed.")
        if (
            state not in ("Multiple signals", "Demonstration signals")
            and not body.draft.reason
        ):
            raise ValueError("Explain missing or conflicting evidence.")
        result.update(status="completed", ended_at=now)
    return result


def update(db, settings, key, body):
    with db.begin():
        row = repo.fetch(db, key, body.bdm_code, True)
        pins = repo.coordinates(db) if body.location else {}
        values = changes(
            row, body, settings, pins, db.scalar(select(func.clock_timestamp()))
        )
        repo.store(db, row, values)
        return public({**row, **values})
