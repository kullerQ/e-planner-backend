"""add trigger to manage completed_at on tasks.

Revision ID: 354340b6edb0
Revises: 1f8b63ed2e11
Create Date: 2026-04-13 20:01:36.940251

"""

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "354340b6edb0"
down_revision = "1f8b63ed2e11"
branch_labels = None
depends_on = None

_FUNCTION_NAME = "set_task_completed_at"
_TRIGGER_NAME = "trg_tasks_set_completed_at"
_TABLE_NAME = "tasks"


def upgrade() -> None:
    """Run the migration."""
    op.execute(sa.text(f"""
        CREATE OR REPLACE FUNCTION {_FUNCTION_NAME}()
        RETURNS TRIGGER
        LANGUAGE plpgsql
        AS $$
        BEGIN
            IF NEW.status = 'completed' AND OLD.status IS DISTINCT FROM 'completed' THEN
                NEW.completed_at = now();
            ELSIF NEW.status != 'completed' AND OLD.status = 'completed' THEN
                NEW.completed_at = NULL;
            END IF;
            RETURN NEW;
        END;
        $$;
    """))

    op.execute(sa.text(f"""
        CREATE TRIGGER {_TRIGGER_NAME}
        BEFORE UPDATE ON {_TABLE_NAME}
        FOR EACH ROW
        EXECUTE FUNCTION {_FUNCTION_NAME}();
    """))


def downgrade() -> None:
    """Undo the migration."""
    op.execute(sa.text(f"DROP TRIGGER IF EXISTS {_TRIGGER_NAME} ON {_TABLE_NAME};"))
    op.execute(sa.text(f"DROP FUNCTION IF EXISTS {_FUNCTION_NAME}();"))

