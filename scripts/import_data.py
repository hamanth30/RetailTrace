"""Run from the repository root with python -m scripts.import_data."""

import argparse
import csv
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy import select, text

from backend.app.db import Settings, engine_for
from backend.app.schema_v1 import bdms, billing, outlets, visits
from scripts.analyze_data import ALIASES, DATES, ROOT, fingerprint

SOURCES = {
    bdms: ("bdms", 12, "BDM Code,Name,Territory,Phone,Joined"),
    outlets: (
        "outlets",
        820,
        "Outlet Code,Outlet Name,Type,Town,Owner Name,Phone,Onboarded,Credit Days,Latitude,Longitude,Status",
    ),
    billing: ("billing-monthly", 2142, "Outlet Code,Month,Units,Value"),
    visits: (
        "visit-log",
        5904,
        "Visit ID,BDM Code,BDM Name,Outlet Code,Outlet Name,Visit Date,Check In,Duration (mins),Purpose,Remarks",
    ),
}


def headers(table, reader):
    names = SOURCES[table][2].split(",")
    if next(reader, None) != names:
        raise ValueError("Header mismatch in " + table.name)
    return names


def convert(label, value):
    if not value.strip():
        return None
    if label in DATES:
        for fmt in DATES[label]:
            try:
                parsed = datetime.strptime(value, fmt)
                return parsed.time() if label == "Check In" else parsed.date()
            except ValueError:
                continue
        raise ValueError
    if label in ("Value", "Latitude", "Longitude"):
        number = Decimal(value)
        if not number.is_finite():
            raise ValueError
        if label != "Value" and abs(number) > (90 if label == "Latitude" else 180):
            raise ValueError
        return number
    if label in ("Units", "Duration (mins)"):
        return int(value)
    pattern = {
        "Outlet Code": "OA[0-9]{4}",
        "BDM Code": "BDM[0-9]{3}",
        "Visit ID": "V[0-9]{5}",
    }.get(label)
    if pattern and not re.fullmatch(pattern, value):
        raise ValueError
    return value


def key(table, row):
    return tuple(row[c.name] for c in table.primary_key)


def load():
    data = {}
    rejected = 0
    for table, (file, count, _) in SOURCES.items():
        rows = data[table] = {}
        with (ROOT / "data/raw" / (file + ".csv")).open(
            encoding="utf-8-sig", newline=""
        ) as f:
            reader = csv.reader(f, strict=True)
            names = headers(table, reader)
            for values in reader:
                try:
                    row = {
                        name.lower()
                        .replace(" ", "_")
                        .replace("(", "")
                        .replace(")", ""): convert(name, v)
                        for name, v in zip(names, values, strict=True)
                    }
                    if table is outlets:
                        town = row["town"].title()
                        row["reporting_town"] = ALIASES.get(town, town)
                    pk = key(table, row)
                    if pk in rows or any(
                        row[c.name] is None and not c.nullable for c in table.c
                    ):
                        raise ValueError
                    if any(
                        (row[fk.parent.name],) not in data[fk.column.table]
                        for fk in table.foreign_keys
                    ):
                        raise ValueError
                    rows[pk] = row
                except (ValueError, InvalidOperation, AttributeError):
                    rejected += 1
                    print(table.name, "invalid or duplicate at line", reader.line_num)
        print(table.name, len(rows), "valid")
    if rejected or any(len(data[t]) != s[1] for t, s in SOURCES.items()):
        raise SystemExit(f"Snapshot failed. rejected={rejected} inserted=0")
    return data


def read_table(conn, t):
    return {key(t, row): dict(row) for row in conn.execute(select(t)).mappings()}


def sync(conn, data, verify=False):
    pending = {}
    conflicts = unchanged = 0
    for t, source in data.items():
        current = read_table(conn, t)
        pending[t] = [row for k, row in source.items() if k not in current]
        for k, row in current.items():
            if source.get(k) != row:
                conflicts += 1
            else:
                unchanged += 1
    if conflicts or (verify and any(pending.values())):
        raise ValueError(
            f"conflicts={conflicts} unchanged={unchanged} missing={sum(map(len, pending.values()))} inserted=0"
        )
    for t, rows in pending.items():
        if rows:
            conn.execute(t.insert(), rows)
    for t, source in data.items():
        if read_table(conn, t) != source:
            raise ValueError("Database verification failed")
    return {
        "inserted": sum(map(len, pending.values())),
        "unchanged": unchanged,
        "rejected": 0,
        "conflicts": 0,
    }


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    for arg in ("dry-run", "import", "verify"):
        mode.add_argument("--" + arg, action="store_true")
    args = parser.parse_args()
    hashes = fingerprint()
    data = load()
    baseline = (ROOT / "scripts/snapshot.sha256").read_text(encoding="utf-8")
    if any(f"{file}.csv {digest}" not in baseline for file, digest in hashes.items()):
        raise SystemExit(
            "Input differs from audited snapshot. Review before proceeding."
        )

    def check():
        if hashes != fingerprint():
            raise SystemExit("Source changed")

    if args.dry_run:
        check()
        print("Dry run. 30 headers, rejected=0, source hashes unchanged")
        return
    with engine_for(Settings()).begin() as conn:
        if args.verify:
            conn.execute(text("SET TRANSACTION READ ONLY"))
        try:
            result = sync(conn, data, args.verify)
        except ValueError as exc:
            raise SystemExit(str(exc)) from None
        stats = conn.execute(
            text("""
            SELECT (SELECT count(DISTINCT outlet_code) FROM monthly_billing),
                   (SELECT count(*) FROM outlets o WHERE NOT EXISTS
                      (SELECT 1 FROM monthly_billing b WHERE b.outlet_code=o.outlet_code)),
                   (SELECT count(*) FROM (SELECT outlet_code FROM monthly_billing
                      WHERE value>0 GROUP BY outlet_code HAVING count(*)=6) positive),
                   (SELECT count(*) FROM outlets WHERE latitude IS NULL OR longitude IS NULL)
        """)
        ).one()
        if tuple(stats) != (492, 328, 223, 108):
            raise SystemExit("Snapshot statistics differ")
        check()
    print(result, "All database rows and counts match. Source hashes unchanged.")


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001 - sanitize at the process or HTTP boundary
        raise SystemExit(
            "Operation failed. Check inputs, schema and database access."
        ) from None
