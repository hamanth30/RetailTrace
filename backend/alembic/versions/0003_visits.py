from alembic import op

from backend.app.visits.schema import actions, sessions

revision = "0003"
down_revision = "0002"


def upgrade():
    for table in (sessions, actions):
        table.create(op.get_bind(), checkfirst=False)


def downgrade():
    raise RuntimeError("Destructive downgrade disabled")
