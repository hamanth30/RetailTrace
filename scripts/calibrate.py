"""Reproduce both historical policies from original CSV files. Opt in to Neon separately."""

import argparse
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal
from statistics import median

from backend.app.domain.priority import POLICY
from backend.app.priority_service import calculate
from scripts import analyze_data as audit
from scripts.import_data import bdms, billing, load, outlets, visits

DAY = date.fromisoformat(audit.REFERENCE)
SAMPLES = ["OA0595", "OA0363", "OA0101", "OA0207", "OA0057"]


def local():
    data = load()
    managers = {r["territory"]: r["bdm_code"] for r in data[bdms].values()}
    events = defaultdict(list)
    for r in data[visits].values():
        if r["visit_date"] <= DAY:
            events[r["outlet_code"]].append(r)
    ids = []
    activity = []
    for row in data[outlets].values():
        key = row["outlet_code"]
        candidate = managers[row["reporting_town"]]
        group = events[key]
        status = (
            "Ambiguous"
            if any(v["bdm_code"] != candidate for v in group)
            else "Inferred"
        )
        ids.append({**row, "candidate": candidate, "assignment": status})
        if group:
            days = [v["visit_date"] for v in group]
            activity.append(
                (
                    key,
                    len(days),
                    max(days),
                    sum(d > DAY - timedelta(days=30) for d in days),
                )
            )
    return calculate((ids, data[billing].values(), activity), DAY)


def baseline():
    frames = [
        audit.pd.read_csv(
            audit.ROOT / "data/raw" / f"{n}.csv", dtype="string", keep_default_na=False
        )
        for n in audit.FILES
    ]
    return audit.analyze(frames)[1]


def crosscheck(rows, old):
    """Independent Decimal reconstruction of Phase 1 on the frozen snapshot."""
    for r in rows:
        b = r.billing
        expected = old.at[r.outlet_code, "points"]
        if (
            not b.previous
            or not b.current
            or r.visits.days is None
            or not b.prior_average
        ):
            if not audit.pd.isna(expected):
                raise ValueError("Prototype eligibility mismatch")
            continue
        age = min(Decimal(r.visits.days) / 30, 1)
        scale = min(b.prior_average / 2108080, 1)
        numerator = 30 * age + 20 * scale
        denominator = 65
        if b.current.value == 0:
            numerator += 15
        elif b.previous.value:
            denominator += 35
            numerator += 35 * max(0, 1 - b.current.value / b.previous.value)
        actual = round(100 * numerator / denominator, 2)
        if actual != Decimal(str(expected)):
            raise ValueError("Prototype score mismatch")


def report(rows, old):
    lines = [
        "# Scoring validation · 31 July 2026",
        f"Policy {POLICY.version}. Rebuild with python -m scripts.calibrate. Local CSV replay uses all four audited originals and the production calculator. Ranks reset within each candidate territory and category. Scores across categories have different meanings.",
        "## Distribution",
        "Counts follow High / Medium / Low / Review. Sensitivity moves both cutoffs by five points without changing eligibility. Medians exclude unscored rows.",
        "|Model|Evaluated|Scored|Min|Median|Max|70 / 40|75 / 45|80 / 50|",
        "|---|---|---|---|---|---|---|---|",
    ]

    def bands(scores, n, high=75, medium=45):
        return " / ".join(
            map(
                str,
                [
                    sum(v >= high for v in scores),
                    sum(medium <= v < high for v in scores),
                    sum(v < medium for v in scores),
                    n - len(scores),
                ],
            )
        )

    def stats(name, scores, n):
        lines.append(
            f"|{name}|{n}|{len(scores)}|{min(scores):.2f}|{median(scores):.2f}|{max(scores):.2f}|"
            + "|".join(bands(scores, n, h, h - 30) for h in (70, 75, 80))
            + "|"
        )

    stats("Prototype", old.points.dropna().tolist(), len(old))
    for cat in ("recovery", "coverage"):
        group = [r for r in rows if r.category == cat]
        stats(cat, [r.score for r in group if r.score is not None], len(group))
    for field in ("candidate", "type"):
        lines.extend(
            [
                f"## By {field}",
                "|Group|Total|Prototype H/M/L/R|Recovery H/M/L/R|Coverage H/M/L/R|Ambiguous|",
                "|---|---|---|---|---|---|",
            ]
        )
        for key in sorted({getattr(r, field) for r in rows}):
            group = [r for r in rows if getattr(r, field) == key]
            values = old.loc[[r.outlet_code for r in group], "points"].dropna().tolist()
            counts = [bands(values, len(group))]
            for cat in ("recovery", "coverage"):
                scores = [r.score for r in group if r.category == cat]
                counts.append(bands([s for s in scores if s is not None], len(scores)))
            lines.append(
                f"|{key}|{len(group)}|"
                + "|".join(counts)
                + f"|{sum(r.assignment == 'Ambiguous' for r in group)}|"
            )
    lines += [
        "## Evidence checks",
        "|Cohort|Total|Previously unscored|Recovery|Coverage|High coverage|",
        "|---|---|---|---|---|---|",
    ]
    for name, criterion in [
        ("No billing", lambda r: not r.billing.observed_months),
        ("Missing either period", lambda r: "missing" in r.billing.status),
        ("Potential at cap", lambda r: (r.billing.prior_average or 0) >= POLICY.cap),
        ("No recorded visit", lambda r: r.visits.no_recorded_visits),
        ("Ambiguous", lambda r: r.assignment == "Ambiguous"),
        (
            "Explicit current zero",
            lambda r: r.billing.current and r.billing.current.value == 0,
        ),
    ]:
        group = [r for r in rows if criterion(r)]
        lines.append(
            f"|{name}|{len(group)}|{sum(old.at[r.outlet_code, 'band'] == 'Review' for r in group)}|{sum(r.category == 'recovery' for r in group)}|{sum(r.category == 'coverage' for r in group)}|{sum(r.category == 'coverage' and r.priority == 'High' for r in group)}|"
        )
    lines += [
        "## Worked examples",
        "Points use full precision before rounding. Only aggregate results and demonstration codes are included.",
    ]
    lookup = {r.outlet_code: r for r in rows}
    for code in SAMPLES:
        r = lookup[code]
        old_score = old.at[code, "points"]
        prior = "Review" if audit.pd.isna(old_score) else str(old_score)
        parts = " + ".join(f"{f.name} {f.points}" for f in r.factors)
        lines.extend(
            [
                f"### {code} · {r.candidate} · {r.assignment}",
                f"Prototype {prior}. {r.category} rank {r.rank}, {r.priority}. {parts} = {r.score}.",
                " ".join(r.reasons + [r.focus]),
            ]
        )
    return "\n\n".join(lines).replace("|\n\n|", "|\n|") + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    before = audit.fingerprint()
    old = baseline()
    rows = local()
    crosscheck(rows, old)
    if args.live:
        from scripts.verify_priority import verify

        verify(rows)
    if before != audit.fingerprint():
        raise SystemExit("Source hashes changed")
    (audit.ROOT / "docs/SCORING_VALIDATION.md").write_text(
        report(rows, old), encoding="utf-8"
    )
    print("Replayed", len(rows), "outlets. Four SHA-256 hashes unchanged.")


if __name__ == "__main__":
    main()
