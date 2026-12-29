from alembic import op

from backend.app.auth_schema import sessions, users

revision = "0004"
down_revision = "0003"


def upgrade():
    for table in (users, sessions):
        table.create(op.get_bind(), checkfirst=False)


def downgrade():
    raise RuntimeError("Destructive downgrade disabled")
