import pytest
from pydantic import ValidationError
from sqlalchemy.exc import OperationalError

from backend.app.db import Settings
from scripts.check_db import diagnostic


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("getaddrinfo failed", "DNS"),
        ("password authentication failed", "Authentication"),
        ("connection timeout expired", "Connection timed out"),
        ("certificate verify failed", "TLS"),
        ("unknown", "PostgreSQL driver error"),
    ],
)
def test_safe_error(message, expected):
    error = OperationalError(None, None, Exception(message + " private-marker"))
    result = diagnostic(error)
    assert result.startswith(expected)
    assert "private-marker" not in result


def test_invalid_scheme():
    with pytest.raises(ValidationError) as exc:
        Settings(database_url="invalid-private-marker")
    result = diagnostic(exc.value)
    assert "DATABASE_URL" in result
    assert "private-marker" not in result


@pytest.mark.parametrize(
    ("suffix", "hint"),
    [
        ("user:private-marker@host/db", "sslmode"),
        ("user:private-marker@host/?sslmode=require", "/DATABASE"),
        ("user:private-marker@/db", "host"),
        (":private-marker@host/db", "login"),
        ("user:private-marker@host:bad/db", "port"),
        ("user:private-marker@host/db?user=test", "conflicting"),
    ],
)
def test_url_errors(suffix, hint):
    with pytest.raises(ValidationError) as exc:
        Settings(database_url="postgresql+psycopg://" + suffix)
    result = diagnostic(exc.value)
    assert hint in result
    assert "private-marker" not in result


def test_provider_options():
    Settings(
        database_url="postgresql+psycopg://user:placeholder@host/db?sslmode=require&channel_binding=require"
    )


def test_client_tls():
    from unittest.mock import Mock

    from scripts.check_db import client_tls

    conn = Mock()
    driver = conn.connection.driver_connection
    driver.pgconn.ssl_in_use = 1
    assert client_tls(conn, "remote.example")
    driver.pgconn.ssl_in_use = 0
    with pytest.raises(SystemExit, match="not encrypted"):
        client_tls(conn, "remote.example")
    assert not client_tls(conn, "localhost")
