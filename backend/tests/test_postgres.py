"""Opt-in verification of the supplied snapshot on the original Neon database."""

import os

import pytest
from sqlalchemy import text

from backend.app.db import Settings, engine_for
from scripts.import_data import load, sync


@pytest.mark.skipif(
    os.getenv("VERIFY_ORIGINAL_PG") != "yes",
    reason="requires authorized read-only access to the original database",
)
def test_original_snapshot():
    data = load()
    try:
        engine = engine_for(Settings(_env_file=".env"))
        with engine.connect() as conn:
            conn.execute(
                text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            )
            if conn.scalar(text("SHOW transaction_read_only")) != "on":
                pytest.fail("Read-only transaction required")
            if not conn.connection.driver_connection.pgconn.ssl_in_use:
                pytest.fail("TLS required")
            totals = sync(conn, data, verify=True)
            assert totals == {
                "inserted": 0,
                "unchanged": 8878,
                "conflicts": 0,
                "rejected": 0,
            }
            counts = conn.execute(
                text("""
                SELECT
                  (SELECT count(*) - count(DISTINCT bdm_code) FROM bdms),
                  (SELECT count(*) - count(DISTINCT outlet_code) FROM outlets),
                  (SELECT count(*) - count(DISTINCT (outlet_code, month)) FROM monthly_billing),
                  (SELECT count(*) - count(DISTINCT visit_id) FROM historical_visits),
                  (SELECT count(*) FROM monthly_billing b LEFT JOIN outlets o USING (outlet_code)
                    WHERE o.outlet_code IS NULL),
                  (SELECT count(*) FROM historical_visits v LEFT JOIN outlets o USING (outlet_code)
                    LEFT JOIN bdms b USING (bdm_code)
                    WHERE o.outlet_code IS NULL OR b.bdm_code IS NULL),
                  (SELECT count(*) FROM historical_visits WHERE check_in IS NULL),
                  (SELECT count(*) FROM historical_visits WHERE duration_mins IS NULL),
                  (SELECT count(*) FROM monthly_billing WHERE value = 0)
            """)
            ).one()
            assert tuple(counts[:6]) == (0,) * 6
            assert tuple(counts[6:8]) == (14, 811)
            assert counts[8] > 0
            print(
                "Zero duplicate keys and orphaned rows. Explicit zero billing rows:",
                counts[8],
            )
    except AssertionError:
        raise
    except Exception:  # noqa: BLE001 - avoid emitting driver details
        pytest.fail("Read-only snapshot verification failed", pytrace=False)
