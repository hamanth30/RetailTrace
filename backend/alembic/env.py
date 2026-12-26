from alembic import context

from backend.app.db import Settings, engine_for
from backend.app.schema_v1 import metadata


def run(**kwargs):
    context.configure(target_metadata=metadata, **kwargs)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run(dialect_name="postgresql", literal_binds=True)
else:
    try:
        with engine_for(Settings()).connect() as connection:
            run(connection=connection)
    except Exception:  # noqa: BLE001 - sanitize at the process or HTTP boundary
        raise SystemExit(
            "Migration unavailable. Check configuration, privileges and revision."
        ) from None
