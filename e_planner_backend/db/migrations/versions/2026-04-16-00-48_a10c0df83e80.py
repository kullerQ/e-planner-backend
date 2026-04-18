"""change deleted_at trigger to include updating deleted_auto_at.

Revision ID: a10c0df83e80
Revises: 514e4ca3c3bb
Create Date: 2026-04-16 00:48:43.903763

"""

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "a10c0df83e80"
down_revision = "514e4ca3c3bb"
branch_labels = None
depends_on = None


_FUNCTION_NAME = "set_task_deleted_at"
_TRIGGER_NAME = "trg_tasks_set_deleted_at"
_TABLE_NAME = "tasks"


def upgrade() -> None:
    """Run the migration."""
    op.execute(sa.text(f"""
        CREATE OR REPLACE FUNCTION {_FUNCTION_NAME}()
        RETURNS TRIGGER
        LANGUAGE plpgsql
        AS $$
        BEGIN
            IF NEW.is_deleted = true AND OLD.is_deleted IS DISTINCT FROM true THEN
                NEW.deleted_at = now();
                NEW.deleted_auto_at = now() + INTERVAL '7 days';
            ELSIF NEW.is_deleted != true AND OLD.is_deleted = true THEN
                NEW.deleted_at = NULL;
                NEW.deleted_auto_at = NULL;
            END IF;
            RETURN NEW;
        END;
        $$;
    """))


def downgrade() -> None:
    """Undo the migration."""
    op.execute(sa.text(f"DROP TRIGGER IF EXISTS {_TRIGGER_NAME} ON {_TABLE_NAME};"))
    op.execute(sa.text(f"DROP FUNCTION IF EXISTS {_FUNCTION_NAME}();"))
