from alembic import op

from backend.app.planning.schema import items, plans

revision="0002"
down_revision="0001"

def upgrade():
    for table in (plans,items):
        table.create(op.get_bind(),checkfirst=False)

def downgrade():
    raise RuntimeError("Destructive downgrade disabled")
