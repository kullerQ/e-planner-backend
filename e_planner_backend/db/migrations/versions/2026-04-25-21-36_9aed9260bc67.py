"""change existing on-update triggers to run on insert too.

Revision ID: 9aed9260bc67
Revises: d4e9a1c2f7b3
Create Date: 2026-04-25 21:36:26.589954

"""

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "9aed9260bc67"
down_revision = "87851f581414"
branch_labels = None
depends_on = None


_TABLE_NAME = "tasks"

_COMPLETED_FUNCTION_NAME = "set_task_completed_at"
_COMPLETED_TRIGGER_NAME = "trg_tasks_set_completed_at"

_DELETED_FUNCTION_NAME = "set_task_deleted_at"
_DELETED_TRIGGER_NAME = "trg_tasks_set_deleted_at"


def upgrade() -> None:
    """Run the migration."""
    # Replace completed_at trigger function so it covers INSERT too.
    op.execute(sa.text(f"""
        CREATE OR REPLACE FUNCTION {_COMPLETED_FUNCTION_NAME}()
        RETURNS TRIGGER
        LANGUAGE plpgsql
        AS $$
        BEGIN
            IF TG_OP = 'INSERT' THEN
                IF NEW.status = 'completed' AND NEW.completed_at IS NULL THEN
                    NEW.completed_at = now();
                END IF;
            ELSE
                IF NEW.status = 'completed' AND OLD.status IS DISTINCT FROM 'completed' THEN
                    NEW.completed_at = now();
                ELSIF NEW.status != 'completed' AND OLD.status = 'completed' THEN
                    NEW.completed_at = NULL;
                END IF;
            END IF;
            RETURN NEW;
        END;
        $$;
    """))

    op.execute(sa.text(
        f"DROP TRIGGER IF EXISTS {_COMPLETED_TRIGGER_NAME} ON {_TABLE_NAME};"
    ))
    op.execute(sa.text(f"""
        CREATE TRIGGER {_COMPLETED_TRIGGER_NAME}
        BEFORE INSERT OR UPDATE ON {_TABLE_NAME}
        FOR EACH ROW
        EXECUTE FUNCTION {_COMPLETED_FUNCTION_NAME}();
    """))

    # Replace deleted_at trigger function so it covers INSERT too.
    op.execute(sa.text(f"""
        CREATE OR REPLACE FUNCTION {_DELETED_FUNCTION_NAME}()
        RETURNS TRIGGER
        LANGUAGE plpgsql
        AS $$
        BEGIN
            IF TG_OP = 'INSERT' THEN
                IF NEW.is_deleted = true AND NEW.deleted_at IS NULL THEN
                    NEW.deleted_at = now();
                    NEW.deleted_auto_at = now() + INTERVAL '7 days';
                END IF;
            ELSE
                IF NEW.is_deleted = true AND OLD.is_deleted IS DISTINCT FROM true THEN
                    NEW.deleted_at = now();
                    NEW.deleted_auto_at = now() + INTERVAL '7 days';
                ELSIF NEW.is_deleted != true AND OLD.is_deleted = true THEN
                    NEW.deleted_at = NULL;
                    NEW.deleted_auto_at = NULL;
                END IF;
            END IF;
            RETURN NEW;
        END;
        $$;
    """))

    op.execute(sa.text(
        f"DROP TRIGGER IF EXISTS {_DELETED_TRIGGER_NAME} ON {_TABLE_NAME};"
    ))
    op.execute(sa.text(f"""
        CREATE TRIGGER {_DELETED_TRIGGER_NAME}
        BEFORE INSERT OR UPDATE ON {_TABLE_NAME}
        FOR EACH ROW
        EXECUTE FUNCTION {_DELETED_FUNCTION_NAME}();
    """))


def downgrade() -> None:
    """Undo the migration."""
    # Restore UPDATE-only completed_at trigger.
    op.execute(sa.text(f"""
        CREATE OR REPLACE FUNCTION {_COMPLETED_FUNCTION_NAME}()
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

    op.execute(sa.text(
        f"DROP TRIGGER IF EXISTS {_COMPLETED_TRIGGER_NAME} ON {_TABLE_NAME};"
    ))
    op.execute(sa.text(f"""
        CREATE TRIGGER {_COMPLETED_TRIGGER_NAME}
        BEFORE UPDATE ON {_TABLE_NAME}
        FOR EACH ROW
        EXECUTE FUNCTION {_COMPLETED_FUNCTION_NAME}();
    """))

    # Restore UPDATE-only deleted_at trigger.
    op.execute(sa.text(f"""
        CREATE OR REPLACE FUNCTION {_DELETED_FUNCTION_NAME}()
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

    op.execute(sa.text(
        f"DROP TRIGGER IF EXISTS {_DELETED_TRIGGER_NAME} ON {_TABLE_NAME};"
    ))
    op.execute(sa.text(f"""
        CREATE TRIGGER {_DELETED_TRIGGER_NAME}
        BEFORE UPDATE ON {_TABLE_NAME}
        FOR EACH ROW
        EXECUTE FUNCTION {_DELETED_FUNCTION_NAME}();
    """))
