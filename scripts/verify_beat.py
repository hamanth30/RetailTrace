"""Read-only verification for the explicitly authorized demonstration week."""

import argparse
from datetime import date

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from backend.app.db import Settings, engine_for
from backend.app.planning.repository import read
from backend.app.planning.schema import items, plans
from scripts.check_db import client_tls


def check():
    parser = argparse.ArgumentParser()
    parser.add_argument("--empty", action="store_true")
    args = parser.parse_args()
    settings = Settings(_env_file=".env")
    with Session(engine_for(settings)) as db, db.begin():
        db.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"))
        conn = db.connection()
        client_tls(conn, conn.engine.url.host)
        inspector = inspect(conn)
        for table in (plans, items):
            if set(table.c.keys()) != {
                c["name"] for c in inspector.get_columns(table.name)
            }:
                raise SystemExit("Unexpected columns")
            if len(inspector.get_check_constraints(table.name)) != (
                1 if table is plans else 4
            ):
                raise SystemExit("Check constraints differ")
        if not any(
            c["column_names"] == ["bdm_code", "week", "position"]
            for c in inspector.get_unique_constraints(items.name)
        ):
            raise SystemExit("Unique position constraint missing")
        plan = read(db, "BDM009", date(2026, 12, 28), 10)
        print(
            "Columns, checks and unique position verified. Revision",
            plan.revision,
            "items",
            len(plan.items),
            "active",
            plan.planned,
        )
        if args.empty:
            if plan.revision or plan.items:
                raise SystemExit("Week not empty. Stop.")
            return
        if len(plan.items) != 2 or plan.planned != 1 or plan.revision != 3:
            raise SystemExit("Unexpected demonstration state")
        for stop in plan.items:
            if (
                stop.outlet_code == "OA0595"
                and stop.source == "recovery"
                and stop.status == "planned"
            ):
                print("OA0595 recovery planned", stop.day)
            elif (
                stop.source == "coverage"
                and stop.status == "cancelled"
                and [h["action"] for h in stop.history] == ["rescheduled", "cancelled"]
            ):
                print(
                    stop.outlet_code,
                    "coverage rescheduled and cancelled, history verified",
                )
            else:
                raise SystemExit("Unexpected item state")


if __name__ == "__main__":
    try:
        check()
    except Exception:  # noqa: BLE001 - do not expose driver details
        raise SystemExit("Plan verification failed") from None
