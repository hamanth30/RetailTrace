"""Run only the separately approved checkpoint."""

import argparse
import json
import os
import secrets
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

from alembic.config import Config
from alembic.operations import Operations
from alembic.runtime.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import func, inspect, select, text

from backend.app.auth import hasher
from backend.app.auth_schema import sessions, users
from backend.app.db import Settings, engine_for
from backend.app.directory import b
from scripts.analyze_data import fingerprint
from scripts.check_db import client_tls
from scripts.field_smoke import inspect_state
from scripts.import_data import load

vault = Path(".private/accounts.dpapi")


def protect(data):
    return subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            """
 $ErrorActionPreference='Stop'
 Add-Type -AssemblyName System.Security
 $plain=[Console]::In.ReadToEnd()
 $bytes=[Text.Encoding]::UTF8.GetBytes($plain)
 [Convert]::ToBase64String([Security.Cryptography.ProtectedData]::Protect($bytes,$null,'CurrentUser'))
 """,
        ],
        input=json.dumps(data).encode(),
        capture_output=True,
        check=True,
    ).stdout.strip()


def check(conn, revision):
    if not client_tls(conn, conn.engine.url.host):
        raise RuntimeError
    if conn.execute(
        text(
            "select current_database(),current_user,rolsuper from pg_roles where rolname=current_user"
        )
    ).one() != (conn.engine.url.database, conn.engine.url.username, False):
        raise RuntimeError
    if conn.scalar(text("select version_num from alembic_version")) != revision:
        raise RuntimeError


def create_manager(conn, username, password):
    check(conn, "0004")
    if conn.scalar(
        select(func.count()).select_from(users).where(users.c.role == "manager")
    ):
        raise RuntimeError("Manager exists")
    if not 1 <= len(password) <= 128:
        raise ValueError
    conn.execute(
        users.insert().values(
            user_id=uuid4(),
            username=username.strip().lower(),
            role="manager",
            bdm_code=None,
            password_hash=hasher.hash(password),
        )
    )
    if (
        conn.scalar(
            select(func.count())
            .select_from(users)
            .where(users.c.role == "manager", users.c.is_active)
        )
        != 1
    ):
        raise RuntimeError


def provision(conn):
    codes = sorted(conn.scalars(select(b.bdm_code)))
    if codes != [f"BDM{i:03}" for i in range(1, 13)]:
        raise RuntimeError
    mapping = {k.lower(): k for k in codes}
    existing = {
        r.username: r.bdm_code
        for r in conn.execute(
            select(users.c.username, users.c.bdm_code).where(users.c.role == "bdm")
        )
    }
    if existing == mapping:
        print("Accounts already mapped. No resets.")
        return
    if (
        existing
        or vault.exists()
        or os.environ.get("USERNAME", "").lower().startswith("codexsandbox")
    ):
        raise RuntimeError
    passwords = {name: secrets.token_urlsafe(24) for name in mapping}
    blob = protect(passwords)
    if not blob:
        raise RuntimeError
    conn.execute(
        users.insert(),
        [
            {
                "user_id": uuid4(),
                "username": name,
                "role": "bdm" if code else "manager",
                "password_hash": hasher.hash(passwords[name]),
                "bdm_code": code,
            }
            for name, code in mapping.items()
        ],
    )
    vault.parent.mkdir(exist_ok=True)
    with vault.open("xb") as stream:
        stream.write(blob)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("checkpoint", choices=["migrate", "provision", "manager"])
    mode = parser.parse_args().checkpoint
    settings = Settings(_env_file=".env")
    data = load()
    hashes = fingerprint()
    if not all(
        f"{k}.csv {v}" in Path("scripts/snapshot.sha256").read_text()
        for k, v in hashes.items()
    ):
        raise RuntimeError
    revision = "0003" if mode == "migrate" else "0004"
    before = inspect_state(settings, data, revision)
    engine = engine_for(settings)
    with engine.begin() as conn:
        check(conn, revision)
        if mode == "migrate":
            migration = ScriptDirectory.from_config(
                Config("backend/alembic.ini")
            ).get_revision("0004")
            with Operations.context(MigrationContext.configure(conn)):
                migration.module.upgrade()
            if (
                conn.execute(
                    text(
                        "update alembic_version set version_num='0004' where version_num='0003'"
                    )
                ).rowcount
                != 1
            ):
                raise RuntimeError
        elif mode == "manager":
            from getpass import getpass

            if not sys.stdin.isatty():
                raise RuntimeError
            username = input("Manager username: ")
            password = getpass("Private password: ")
            if password != getpass("Repeat: "):
                raise ValueError
            create_manager(conn, username, password)
        else:
            provision(conn)
        for table in (users, sessions):
            if {c["name"] for c in inspect(conn).get_columns(table.name)} != set(
                table.c.keys()
            ):
                raise RuntimeError
        check(conn, "0004")
        print(
            "Account and session counts",
            *[
                conn.scalar(select(func.count()).select_from(t))
                for t in (users, sessions)
            ],
        )
    if before != inspect_state(settings, data, "0004") or hashes != fingerprint():
        raise RuntimeError
    print("0004 verified. Business records unchanged.")


if __name__ == "__main__":
    try:
        main()
    except Exception as err:  # noqa: BLE001
        raise SystemExit(
            type(err).__name__
            + " - check revision, account conflicts and local vault before retrying."
        ) from None
