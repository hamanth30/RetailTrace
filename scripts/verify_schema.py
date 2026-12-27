"""Read-only structural verification after authorized migration."""

from sqlalchemy import inspect, text

from backend.app.db import Settings, engine_for
from backend.app.planning.schema import items, plans
from backend.app.schema_v1 import metadata
from backend.app.visits.schema import actions, sessions


def check():
    with engine_for(Settings()).connect() as conn:
        inspector = inspect(conn)
        if conn.scalars(text("SELECT version_num FROM alembic_version")).all() != [
            "0003"
        ]:
            raise SystemExit("Unexpected revision")
        for t in [*metadata.sorted_tables, plans, items, sessions, actions]:
            pk = inspector.get_pk_constraint(t.name)["constrained_columns"]
            links = {
                (
                    tuple(k["constrained_columns"]),
                    k["referred_table"],
                    tuple(k["referred_columns"]),
                )
                for k in inspector.get_foreign_keys(t.name)
            }
            expected = {
                (
                    tuple(e.parent.name for e in fk.elements),
                    fk.referred_table.name,
                    tuple(e.column.name for e in fk.elements),
                )
                for fk in t.foreign_key_constraints
            }
            if pk != list(t.primary_key.columns.keys()) or links != expected:
                raise SystemExit("Key mismatch in " + t.name)
            print(t.name, "PK and FK verified")
        print("Revision 0003 verified")


if __name__ == "__main__":
    try:
        check()
    except Exception:  # noqa: BLE001 - keep driver diagnostics private
        raise SystemExit("Schema verification failed") from None
