"""Approved, read-only comparison of API results with the original CSV replay."""

from fastapi.testclient import TestClient
from sqlalchemy import event

from backend.app.db import Settings
from backend.app.main import create_app


def verify(rows):
    settings = Settings(_env_file=".env")
    app = create_app(settings)
    statements = []

    def observe(conn, cursor, statement, parameters, context, many):
        if not conn.connection.driver_connection.pgconn.ssl_in_use:
            raise RuntimeError("TLS required")
        statements.append(statement.split()[0])

    with TestClient(app) as client:
        event.listen(app.state.engine, "before_cursor_execute", observe)

        def get(path, queries):
            statements.clear()
            response = client.get(settings.api_prefix + path)
            if (
                response.status_code != 200
                or statements != ["SET"] + ["SELECT"] * queries
            ):
                raise SystemExit(
                    f"Verification failed for {path} HTTP {response.status_code}, {len(statements)} statements"
                )
            return response.json()

        for code in sorted({r.candidate for r in rows}):
            expected = [r.model_dump(mode="json") for r in rows if r.candidate == code]
            actual = get(f"/bdms/{code}/recommendations?limit=100", 4)
            if actual != expected:
                raise SystemExit("Territory response differs from source replay")
        summary = get("/bdms/BDM009/recommendations/summary", 4)
        if summary["total"] != 73:
            raise SystemExit("Unexpected summary")
        print(summary)
        for code in ("OA0595", "OA0363", "OA0101", "OA0207", "OA0057"):
            actual = get(f"/outlets/{code}/priority", 3)
            expected = next(r for r in rows if r.outlet_code == code)
            if actual != expected.model_dump(mode="json"):
                raise SystemExit("Detail mismatch")
            print(
                code,
                actual["category"],
                actual["rank"],
                actual["score"],
                actual["billing"]["percent"],
                actual["visits"]["days"],
            )
        print("12 territories matched. 4 SELECTs per list or summary, 3 per detail.")
