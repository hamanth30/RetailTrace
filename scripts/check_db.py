"""Approved read-only connectivity check. Never display connection attributes."""

from pydantic import ValidationError
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from backend.app.db import Settings, engine_for


def diagnostic(error):
    if isinstance(error, ValidationError):
        for issue in error.errors(include_input=False, include_context=False):
            if issue["loc"] == ("database_url",):
                if issue["type"] in {
                    "db_scheme",
                    "db_parse",
                    "db_host",
                    "db_user",
                    "db_name",
                    "db_override",
                    "db_tls",
                }:
                    return "DATABASE_URL: " + issue["msg"]
                return "DATABASE_URL: invalid configuration."
        return "Configuration: check the application settings against .env.example."
    if isinstance(error, DBAPIError):
        original = error.orig
        code = getattr(original, "sqlstate", None)
        # Driver messages may contain private connection details. Return fixed labels only.
        message = str(original).lower()
        if code == "3D000" or ("database " in message and "does not exist" in message):
            return (
                "Database unavailable: verify the database name on the selected branch."
            )
        if (
            code in ("28000", "28P01")
            or "authentication failed" in message
            or "no password supplied" in message
        ):
            return (
                "Authentication failed: verify the role and encoded password privately."
            )
        if code == "42501" or "permission denied" in message:
            return "Permission denied: check database access and schema privileges."
        if any(
            s in message
            for s in (
                "getaddrinfo",
                "translate host",
                "resolve host",
                "name resolution",
            )
        ):
            return "DNS lookup failed: verify the endpoint hostname and network."
        if "timeout" in message or "timed out" in message:
            return (
                "Connection timed out: check endpoint availability and network access."
            )
        if "refused" in message:
            return "Connection refused: check endpoint and port."
        if any(
            s in message
            for s in ("certificate", "channel binding", "ssl error", "tls handshake")
        ):
            return "TLS negotiation failed: verify the provider connection parameters."
        if code and code.startswith("42"):
            return "Connected, but the read-only verification query failed."
        return "PostgreSQL driver error: connection or verification failed."
    return "Local configuration or driver initialization failed."


def client_tls(conn, host):
    # Neon terminates TLS at its proxy. Inspect our own libpq socket.
    active = bool(conn.connection.driver_connection.pgconn.ssl_in_use)
    if not active and host not in ("localhost", "127.0.0.1", "::1"):
        raise SystemExit(
            "Remote client connection is not encrypted. Check TLS settings."
        )
    return active


def main():
    settings = Settings()
    if not settings.database_url:
        raise SystemExit(
            "DATABASE_URL missing. Check the file location and variable name."
        )
    engine = engine_for(settings)
    with engine.connect() as conn:
        tls = client_tls(conn, engine.url.host)
        conn.execute(text("SET TRANSACTION READ ONLY"))
        db, user, version, superuser, usage, create = conn.execute(
            text("""
        SELECT current_database(), current_user, current_setting('server_version'),
        rolsuper,
        has_schema_privilege('public','USAGE'),has_schema_privilege('public','CREATE')
        FROM pg_roles WHERE rolname=current_user
        """)
        ).one()
        if (
            db != engine.url.database
            or user != engine.url.username
            or superuser
            or not usage
        ):
            raise SystemExit("Unexpected database, role or privilege level")
        print(
            "Target and non-superuser role match. PostgreSQL",
            version,
            "TLS",
            tls,
            "public CREATE",
            create,
        )


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # noqa: BLE001 - sanitize at the process boundary
        raise SystemExit(diagnostic(error)) from None
