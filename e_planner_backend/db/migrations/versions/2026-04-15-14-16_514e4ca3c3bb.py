"""add tasks deleted_at update trigger on is_deleted change.

Revision ID: 514e4ca3c3bb
Revises: 6a8996a676a1
Create Date: 2026-04-15 14:16:22.488108

"""

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "514e4ca3c3bb"
down_revision = "6a8996a676a1"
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
            ELSIF NEW.is_deleted != true AND OLD.is_deleted = true THEN
                NEW.deleted_at = NULL;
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

