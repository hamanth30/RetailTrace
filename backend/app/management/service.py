from collections import Counter
from zoneinfo import ZoneInfo

from ..visits.service import public
from .models import Report

IST = ZoneInfo("Asia/Kolkata")


def review(v):
    return v["classification"] not in (
        "Multiple signals",
        "Demonstration signals",
    ) or bool((v["location"] or {}).get("overlap"))


def matches(v, f):
    d = v["started_at"].astimezone(IST).date()
    return (
        v["demo"] == (f.mode == "demo")
        and (not f.start or d >= f.start)
        and (not f.end or d <= f.end)
        and (not f.week or f.week == v["week"])
        and (not f.linkage or (f.linkage == "planned") == bool(v["week"]))
        and (not f.status or f.status == v["status"])
        and (
            not f.evidence
            or (
                review(v)
                if f.evidence == "review"
                else f.evidence == v["classification"]
            )
        )
    )


def summary(visits, tasks):
    statuses = Counter(v["status"] for v in visits)
    planned = sum(bool(v["week"]) for v in visits)
    return {
        "started": len(visits),
        "planned": planned,
        "unplanned": len(visits) - planned,
        "completed": statuses["completed"],
        "active": statuses["active"],
        "abandoned": statuses["abandoned"],
        "review": sum(review(v) for v in visits),
        "open": sum(t["status"] == "open" for t in tasks),
        "overdue": sum(t["overdue"] for t in tasks),
        "closed": sum(t["status"] == "completed" for t in tasks),
        "cancelled": sum(t["status"] == "cancelled" for t in tasks),
    }


def monthly(bills, keys, month):
    rows = [r for r in bills if r["month"] == month and r["outlet_code"] in keys]
    return {
        "month": month,
        "recorded": len(rows),
        "missing": len(keys) - len(rows),
        "positive": sum(r["value"] > 0 for r in rows),
        "zero": sum(r["value"] == 0 for r in rows),
        "units": sum(r["units"] for r in rows) if rows else None,
        "value": sum(r["value"] for r in rows) if rows else None,
    }


def history(bills, stores, logs):
    keys = set(stores)
    dates = sorted({r["month"] for r in bills})
    positive = len(
        {r["outlet_code"] for r in bills if r["outlet_code"] in keys and r["value"] > 0}
    )
    stats = {
        "outlets": len(keys),
        "positive": positive,
        "without_positive": len(keys) - positive,
        "ambiguous": sum(r.assignment == "Ambiguous" for r in stores.values()),
        "visits": sum(n for _, _, n in logs),
        "unique": len({k for _, k, _ in logs}),
    }
    groups = []
    for attr in ("reporting_town", "type"):
        for name in sorted({getattr(r, attr) for r in stores.values()}):
            group = {k for k, r in stores.items() if getattr(r, attr) == name}
            if dates:
                groups.append(
                    dict(
                        group=attr,
                        name=name,
                        outlets=len(group),
                        **monthly(bills, group, dates[-1]),
                    )
                )
    return stats, [monthly(bills, keys, d) for d in dates], groups


def progress(plan):
    valid = [i for i in plan.items if i.status != "cancelled"]
    completed = sum(bool(i.completion) for i in valid)
    return {
        "scheduled": len(plan.items),
        "active": plan.planned,
        "remaining": plan.remaining,
        "completed": completed,
        "demos": sum(i.completion == "demo" for i in valid),
        "pending": plan.planned - completed,
        "cancelled": len(plan.items) - plan.planned,
        "rescheduled": sum(i.status == "rescheduled" for i in valid),
    }


def outcomes(done):
    counts = Counter(
        (topic, a["outcome"])
        for v in done
        for topic, a in v["draft"]["answers"].items()
    )
    return [
        {"topic": k, "outcome": o, "count": n} for (k, o), n in sorted(counts.items())
    ]


def detail(v, by_code):
    row = public(v)
    # Only project fields used by the management reviewer.
    row = {
        k: row[k]
        for k in (
            "id",
            "bdm_code",
            "outlet_code",
            "status",
            "demo",
            "week",
            "classification",
            "started_at",
            "ended_at",
            "seconds",
            "landmark_text",
            "landmark_recorded_at",
            "location_description",
            "checklist",
        )
        if k in row
    }
    row["location"] = (
        {k: v["location"].get(k) for k in ("result", "accuracy", "distance", "overlap")}
        if v.get("location")
        else None
    )
    row["identity"] = {"result": v["identity"]["result"]} if v.get("identity") else None
    if "draft" in v:
        row["draft"] = {k: v["draft"].get(k) for k in ("answers", "reason")}
    return dict(
        row, review=review(v), outlet_name=by_code[v["outlet_code"]].outlet_name
    )


def report(f, day, today, recs, bills, logs, staff, plans, visits, tasks):
    managers = {
        b["bdm_code"]: b
        for b in staff
        if (not f.bdm or f.bdm == b["bdm_code"])
        and (not f.territory or f.territory == b["territory"])
    }
    by_code = {r.outlet_code: r for r in recs if not f.kind or r.type == f.kind}
    stores = {
        k: r
        for k, r in by_code.items()
        if r.candidate in managers or (not f.bdm and not f.territory)
    }
    logs = [(b, k, n) for b, k, n in logs if b in managers and k in by_code]
    stats, months, groups = history(bills, stores, logs)
    weeks = sorted({p.week for p in plans}, reverse=True)
    plans = [
        p for p in plans if p.bdm_code in managers and (not f.week or p.week == f.week)
    ]
    scheduled = {
        i.outlet_code for p in plans for i in p.items if i.status != "cancelled"
    }
    selected = [
        v
        for v in visits
        if v["bdm_code"] in managers and v["outlet_code"] in by_code and matches(v, f)
    ]
    ids = {v["id"] for v in selected}
    actions = [
        dict(t, overdue=t["status"] == "open" and t["due"] < today)
        for t in tasks
        if t["session_id"] in ids
    ]
    done = [v for v in selected if v["status"] == "completed"]
    completed = {v["outlet_code"] for v in done}
    team = []
    for code, b in managers.items():
        candidates = [r for r in stores.values() if r.candidate == code]
        high = {r.outlet_code for r in candidates if r.priority == "High"}
        past = [(k, n) for c, k, n in logs if c == code]
        team.append(
            dict(
                b,
                candidates=len(candidates),
                ambiguous=sum(r.assignment == "Ambiguous" for r in candidates),
                historical=sum(n for k, n in past),
                unique=len({k for k, n in past}),
                high=len(high),
                covered=len(high & completed),
                activity=summary(
                    [v for v in selected if v["bdm_code"] == code],
                    [t for t in actions if t["bdm_code"] == code],
                ),
            )
        )
    priorities = []
    for category in ("recovery", "coverage"):
        for band in ("High", "Medium", "Low", "Review"):
            keys = {
                k
                for k, r in stores.items()
                if r.category == category and r.priority == band
            }
            priorities.append(
                {
                    "category": category,
                    "band": band,
                    "count": len(keys),
                    "scheduled": len(keys & scheduled),
                    "completed": len(keys & completed),
                    "unaddressed": len(keys - scheduled - completed),
                }
            )
    if f.view == "overview":
        records = [
            {
                "outlet_code": k,
                "category": r.category,
                "priority": r.priority,
                "candidate": r.candidate,
                "assignment": r.assignment,
                "rank": r.rank,
                "reason": r.reasons[0] if r.reasons else None,
                "scheduled": k in scheduled,
                "completed": k in completed,
            }
            for k, r in stores.items()
            if (not f.band or r.priority == f.band)
            and (not f.category or r.category == f.category)
            and (
                not f.coverage
                or {
                    "scheduled": k in scheduled,
                    "completed": k in completed,
                    "unaddressed": k not in scheduled | completed,
                }[f.coverage]
            )
        ]
        records.sort(
            key=lambda r: (
                r["category"],
                r["candidate"] or "",
                r["rank"] or 999999,
                r["outlet_code"],
            )
        )
    elif f.view == "activity":
        records = [
            {
                "plan": p.model_dump(exclude={"items"})
                | {
                    "items": [
                        {
                            "outlet_code": item.outlet_code,
                            "day": item.day,
                            "status": item.status,
                            "completion": item.completion,
                            "history": [
                                {k: h[k] for k in ("action", "from", "to") if k in h}
                                for h in item.history
                            ],
                        }
                        for item in p.items
                    ]
                },
                "metrics": progress(p),
            }
            for p in plans
        ]
    elif f.view == "followups":
        records = [
            t
            for t in actions
            if (not f.due or f.due == t["due"])
            and (
                not f.task
                or (t["overdue"] if f.task == "overdue" else t["status"] == f.task)
            )
        ]
    else:
        records = [
            v
            for v in (done if f.view == "insights" else selected)
            if (not f.session or v["id"] == f.session)
            and (not f.outlet or v["outlet_code"] == f.outlet)
            and (
                not f.topic
                or (
                    f.topic in v["draft"]["answers"]
                    and (
                        not f.outcome
                        or v["draft"]["answers"][f.topic]["outcome"] == f.outcome
                    )
                )
            )
        ]
    page = records[f.offset : f.offset + f.limit]
    if f.view in ("evidence", "insights"):
        page = [detail(v, by_code) for v in page]
    return Report(
        reference=day,
        today=today,
        types=sorted({r.type for r in recs}),
        weeks=weeks,
        history=stats,
        months=months,
        breakdown=groups,
        activity=summary(selected, actions),
        managers=team,
        priorities=priorities,
        outcomes=outcomes(done),
        records=page,
        total=len(records),
    )
