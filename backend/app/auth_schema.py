from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    MetaData,
    Table,
    Text,
    Uuid,
    func,
)

from .visits.schema import metadata as previous

metadata = MetaData()
for table in previous.sorted_tables:
    table.to_metadata(metadata)
stamp = DateTime(timezone=True)
users = Table(
    "app_users",
    metadata,
    Column("user_id", Uuid, primary_key=True),
    Column("username", Text, unique=True, nullable=False),
    Column("password_hash", Text, nullable=False),
    Column("role", Text, nullable=False),
    Column("bdm_code", Text, ForeignKey("bdms.bdm_code"), unique=True),
    Column("is_active", Boolean, nullable=False, server_default="true"),
    Column("created_at", stamp, nullable=False, server_default=func.now()),
    Column(
        "updated_at",
        stamp,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    ),
    CheckConstraint("username ~ '^[a-z0-9._-]{3,64}$'"),
    CheckConstraint("password_hash LIKE '$argon2id$%'"),
    CheckConstraint(
        "(role='bdm' AND bdm_code IS NOT NULL) OR (role='manager' AND bdm_code IS NULL)"
    ),
)
sessions = Table(
    "auth_sessions",
    metadata,
    Column("token_digest", Text, primary_key=True),
    Column("user_id", Uuid, ForeignKey(users.c.user_id), nullable=False, index=True),
    Column("created_at", stamp, nullable=False, server_default=func.now()),
    Column("expires_at", stamp, nullable=False, index=True),
    Column("revoked_at", stamp),
    CheckConstraint("length(token_digest)=64 AND expires_at>created_at"),
)
