import datetime
from typing import Literal

from fastapi import Request
from pydantic import ConfigDict, Field, SecretStr, field_validator
from pydantic_core import PydanticCustomError
from pydantic_settings import BaseSettings
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.orm import Session


class Settings(BaseSettings):
    model_config = ConfigDict(hide_input_in_errors=True, extra="ignore")
    database_url: SecretStr | None = None
    visit_radius: float = Field(50, gt=0, le=5000)
    visit_accuracy: float = Field(30, gt=0, le=5000)
    outlet_tokens: dict[str, SecretStr] = Field(default_factory=dict)

    @field_validator("outlet_tokens")
    @classmethod
    def distinct(cls, values):
        import re

        codes = [v.get_secret_value() for v in values.values()]
        if len(set(codes)) != len(codes) or any(
            not re.fullmatch(r"[A-Za-z0-9-]{16,100}", v)
            or v.upper().startswith("DEMO-")
            for v in codes
        ):
            raise ValueError("Use distinct field credentials")
        return values

    app_env: Literal["development", "test", "production"] = "development"
    assessment_demo: bool = False
    render_external_hostname: str | None = None

    @property
    def hosted_origin(self):
        if self.render_external_hostname:
            return "https://" + self.render_external_hostname
        return None

    api_prefix: str = Field("/api/v1", pattern=r"^(/[a-zA-Z0-9_-]+)+$")
    cors_origins: list[str] = ["http://127.0.0.1:5173", "http://localhost:5173"]
    business_timezone: Literal["Asia/Kolkata"] = "Asia/Kolkata"
    week_start: int = Field(0, ge=0, le=6)
    weekly_capacity: int = Field(10, gt=0, le=2147483647)
    historical_reference_date: datetime.date = datetime.date(2026, 7, 31)

    @field_validator("cors_origins")
    @classmethod
    def narrow(cls, values):
        if any("*" in origin or origin == "null" for origin in values):
            raise ValueError("Explicit origins required")
        return values

    @field_validator("database_url")
    @classmethod
    def check_url(cls, secret):
        if secret is None:
            return None
        raw = secret.get_secret_value()
        if not raw.startswith("postgresql+psycopg://"):
            raise PydanticCustomError(
                "db_scheme",
                "Start the URI with postgresql+psycopg:// only. Remove any psql command prefix.",
            )
        try:
            url = make_url(raw)
        except (ArgumentError, ValueError, TypeError):
            raise PydanticCustomError(
                "db_parse", "Check URI syntax, encoded credentials and numeric port."
            ) from None
        if not url.host:
            raise PydanticCustomError("db_host", "Missing host after @.")
        if not url.username:
            raise PydanticCustomError("db_user", "Missing login before the password.")
        if not url.database:
            raise PydanticCustomError("db_name", "Missing /DATABASE after the host.")
        if {"host", "hostaddr", "service", "dbname", "user"}.intersection(url.query):
            raise PydanticCustomError(
                "db_override",
                "Remove conflicting host, hostaddr, service, dbname or user query parameters.",
            )
        if url.host not in ("localhost", "127.0.0.1", "::1") and url.query.get(
            "sslmode"
        ) not in ("require", "verify-ca", "verify-full"):
            raise PydanticCustomError(
                "db_tls",
                "Remote URL needs one sslmode=require, verify-ca or verify-full parameter.",
            )
        return secret


def engine_for(settings):
    if not settings.database_url:
        raise RuntimeError("Database unconfigured")
    return create_engine(
        settings.database_url.get_secret_value(),
        pool_size=2,
        max_overflow=1,
        pool_timeout=5,
        pool_pre_ping=True,
        hide_parameters=True,
        connect_args={"connect_timeout": 6},
    )


def session(request: Request):
    engine = request.app.state.engine
    if engine is None:
        raise RuntimeError("Database unconfigured")
    with Session(engine) as db:
        yield db
