"""add trigger to manage updated_at on users, tasks, task_tags, task_groups and tags.

Revision ID: 6b22b73ef34e
Revises: 354340b6edb0
Create Date: 2026-04-13 20:17:11.061829

"""

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "6b22b73ef34e"
down_revision = "354340b6edb0"
branch_labels = None
depends_on = None

_FUNCTION_NAME = "set_updated_at"
_TABLE_NAMES = ["users", "tasks", "task_tags", "task_groups", "tags"]


def upgrade() -> None:
    """Run the migration."""
    op.execute(sa.text(f"""
        CREATE OR REPLACE FUNCTION {_FUNCTION_NAME}()
        RETURNS TRIGGER
        LANGUAGE plpgsql AS $$
        BEGIN
            NEW.updated_at = now();
            RETURN NEW;
        END;
        $$;
    """))

    for table_name in _TABLE_NAMES:
        trigger_name = f"trg_{table_name}_set_updated_at"
        op.execute(sa.text(f"""
            CREATE TRIGGER {trigger_name}
            BEFORE UPDATE ON {table_name}
            FOR EACH ROW
            EXECUTE FUNCTION {_FUNCTION_NAME}();
        """))


def downgrade() -> None:
    """Undo the migration."""
    for table_name in _TABLE_NAMES:
        trigger_name = f"trg_{table_name}_set_updated_at"
        op.execute(sa.text(f"DROP TRIGGER IF EXISTS {trigger_name} ON {table_name};"))
    op.execute(sa.text(f"DROP FUNCTION IF EXISTS {_FUNCTION_NAME}();"))

