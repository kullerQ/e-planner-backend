import uuid
from collections.abc import Sequence
from datetime import datetime
from typing import Any, ClassVar, cast

from fastapi import Depends
from sqlalchemy import delete, func, select, update
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.engine import CursorResult
from sqlalchemy.ext.asyncio import AsyncSession

from e_planner_backend.db.dependencies import get_db_session
from e_planner_backend.db.models.task import Task, TaskPriority, TaskStatus
from e_planner_backend.db.models.task_tag import TaskTag


class TaskDAO:
    """Data Access Object for Task model."""

    UPDATABLE_FIELDS: ClassVar[frozenset[str]] = frozenset(
        {
            "title",
            "group_id",
            "notes",
            "priority",
            "status",
            "color_hex",
            "color_inherited",
            "due_date",
            "is_deleted",
            "tag_ids",
        }
    )

    BULK_UPDATABLE_FIELDS: ClassVar[frozenset[str]] = frozenset(
        {
            "group_id",
            "priority",
            "status",
        }
    )

    FILTERABLE_FIELDS: ClassVar[frozenset[str]] = frozenset(
        {
            "is_deleted",
            "group_id",
            "status",
            "priority",
        }
    )

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_active_by_id(
        self, user_id: uuid.UUID, task_id: uuid.UUID
    ) -> Task | None:
        """Get task by ID."""

        result = await self.session.execute(
            select(Task).where(
                Task.user_id == user_id, Task.id == task_id, Task.is_deleted.is_(False)
            )
        )
        return result.scalar_one_or_none()

    async def filter_owner_active_ids(
        self, user_id: uuid.UUID, task_ids: list[uuid.UUID]
    ) -> list[uuid.UUID]:
        """Filter task IDs that belong to the user and are not deleted."""
        if not task_ids:
            return []
        result = await self.session.execute(
            select(Task.id).where(
                Task.user_id == user_id,
                Task.id.in_(task_ids),
                Task.is_deleted.is_(False),
            )
        )
        return list(result.scalars().all())

    async def get_deleted_by_id(
        self, user_id: uuid.UUID, task_id: uuid.UUID
    ) -> Task | None:
        """Get a soft-deleted task by ID."""

        result = await self.session.execute(
            select(Task).where(
                Task.user_id == user_id, Task.id == task_id, Task.is_deleted.is_(True)
            )
        )
        return result.scalar_one_or_none()

    async def get_by_id_any(
        self, user_id: uuid.UUID, task_id: uuid.UUID
    ) -> Task | None:
        """Get a task by ID regardless of soft-deletion state."""

        result = await self.session.execute(
            select(Task).where(Task.user_id == user_id, Task.id == task_id)
        )
        return result.scalar_one_or_none()

    async def get_all_filtered(
        self,
        user_id: uuid.UUID,
        due_before: datetime | None = None,
        due_after: datetime | None = None,
        **kwargs: Any,
    ) -> Sequence[Task]:
        """Get all matching tasks for a user."""

        unknown = set(kwargs) - self.FILTERABLE_FIELDS
        if unknown:
            raise ValueError(
                f"TaskDAO.get_all_filtered received unknown filters: {sorted(unknown)}"
            )

        query = select(Task).where(Task.user_id == user_id)
        if due_before:
            query = query.where(Task.due_date <= due_before)
        if due_after:
            query = query.where(Task.due_date >= due_after)

        for key, value in kwargs.items():
            query = query.where(getattr(Task, key) == value)

        result = await self.session.execute(query)
        return result.scalars().all()

    async def create(
        self,
        user_id: uuid.UUID,
        title: str,
        group_id: uuid.UUID | None = None,
        notes: str | None = None,
        status: TaskStatus | None = TaskStatus.TODO,
        priority: TaskPriority | None = TaskPriority.MEDIUM,
        color_hex: str | None = None,
        color_inherited: bool = False,
        due_date: datetime | None = None,
        tag_ids: list[uuid.UUID] | None = None,
    ) -> Task:
        """Create a new task."""

        task = Task(
            user_id=user_id,
            group_id=group_id,
            title=title,
            notes=notes,
            status=status,
            priority=priority,
            color_hex=color_hex,
            color_inherited=color_inherited,
            due_date=due_date,
        )
        self.session.add(task)
        await self.session.flush()
        if tag_ids:
            for tag_id in tag_ids:
                self.session.add(TaskTag(task_id=task.id, tag_id=tag_id))
            await self.session.flush()

        if status == TaskStatus.COMPLETED:
            await self.session.refresh(task)
        return task

    async def update(self, task: Task, **kwargs: Any) -> Task:
        """Update task fields restricted to UPDATABLE_FIELDS."""
        if task is None:
            return task

        unknown = set(kwargs) - self.UPDATABLE_FIELDS
        if unknown:
            raise ValueError(
                f"TaskDAO.update received unknown fields: {sorted(unknown)}"
            )

        if "tag_ids" in kwargs:
            existing_tag_ids_result = await self.session.execute(
                select(TaskTag.tag_id).where(TaskTag.task_id == task.id)
            )
            existing_tag_ids = list(existing_tag_ids_result.scalars().all())
            tag_ids_to_remove = [
                tag_id for tag_id in existing_tag_ids if tag_id not in kwargs["tag_ids"]
            ]
            new_tag_ids = [
                tag_id for tag_id in kwargs["tag_ids"] if tag_id not in existing_tag_ids
            ]

            if tag_ids_to_remove:
                await self.session.execute(
                    delete(TaskTag).where(
                        TaskTag.task_id == task.id,
                        TaskTag.tag_id.in_(tag_ids_to_remove),
                    )
                )

            for tag_id in new_tag_ids:
                self.session.add(TaskTag(task_id=task.id, tag_id=tag_id))
            del kwargs["tag_ids"]

        for key, value in kwargs.items():
            setattr(task, key, value)
        await self.session.flush()
        await self.session.refresh(task)
        return task

    async def soft_delete(self, task: Task) -> Task:
        """Soft delete a task by marking it as deleted."""
        if not task.is_deleted:
            task.is_deleted = True
            await self.session.flush()
            await self.session.refresh(task)
        return task

    async def soft_delete_by_group(
        self, user_id: uuid.UUID, group_id: uuid.UUID
    ) -> int:
        """Soft-delete all active tasks belonging to a group."""
        result = await self.session.execute(
            update(Task)
            .where(
                Task.user_id == user_id,
                Task.group_id == group_id,
                Task.is_deleted.is_(False),
            )
            .values(is_deleted=True)
        )
        await self.session.flush()
        return cast("CursorResult[Any]", result).rowcount

    async def hard_delete(self, task: Task) -> None:
        """Permanently delete a task from the database."""
        if task.is_deleted:
            await self.session.delete(task)
            await self.session.flush()

    async def restore(self, task: Task) -> Task:
        """Restore a soft-deleted task."""
        if task.is_deleted:
            task.is_deleted = False
            await self.session.flush()
            await self.session.refresh(task)
        return task

    async def bulk_soft_delete(
        self, user_id: uuid.UUID, task_ids: list[uuid.UUID]
    ) -> int:
        """Soft delete multiple tasks. Returns count of affected rows."""
        if not task_ids:
            return 0
        result = await self.session.execute(
            update(Task)
            .where(Task.user_id == user_id, Task.id.in_(task_ids))
            .values(is_deleted=True)
        )
        await self.session.flush()
        return cast("CursorResult[Any]", result).rowcount

    async def bulk_hard_delete(
        self, user_id: uuid.UUID, task_ids: list[uuid.UUID]
    ) -> int:
        """Hard delete multiple tasks. Returns count of affected rows."""
        if not task_ids:
            return 0
        result = await self.session.execute(
            delete(Task).where(Task.user_id == user_id, Task.id.in_(task_ids))
        )
        await self.session.flush()
        return cast("CursorResult[Any]", result).rowcount

    async def bulk_update(
        self, user_id: uuid.UUID, task_ids: list[uuid.UUID], **kwargs: Any
    ) -> list[Task]:
        """Bulk update tasks restricted to BULK_UPDATABLE_FIELDS."""
        if not task_ids or not kwargs:
            return []

        unknown = set(kwargs) - self.BULK_UPDATABLE_FIELDS
        if unknown:
            raise ValueError(
                f"TaskDAO.bulk_update received unknown fields: {sorted(unknown)}"
            )

        stmt = (
            update(Task)
            .where(Task.user_id == user_id, Task.id.in_(task_ids))
            .values(**kwargs)
            .returning(Task)
            .execution_options(synchronize_session="fetch")
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def bulk_add_tags(
        self,
        user_id: uuid.UUID,
        task_ids: list[uuid.UUID],
        tag_ids: list[uuid.UUID],
    ) -> list[Task]:
        """Add tags to multiple tasks, ignoring already-existing associations."""
        if not task_ids or not tag_ids:
            return []

        stmt = (
            pg_insert(TaskTag)
            .values(
                [
                    {"task_id": task_id, "tag_id": tag_id}
                    for task_id in task_ids
                    for tag_id in tag_ids
                ]
            )
            .on_conflict_do_nothing(index_elements=["task_id", "tag_id"])
        )
        await self.session.execute(stmt)
        await self.session.flush()

        updated_tasks = await self.session.execute(
            select(Task).where(Task.user_id == user_id, Task.id.in_(task_ids))
        )
        return list(updated_tasks.scalars().all())

    async def permanently_delete_soft_deleted(self, user_id: uuid.UUID) -> int:
        """Permanently delete all soft-deleted tasks for a user."""
        result = await self.session.execute(
            delete(Task).where(
                Task.user_id == user_id,
                Task.is_deleted.is_(True),
            )
        )
        await self.session.flush()
        return cast("CursorResult[Any]", result).rowcount

    async def hard_delete_due_for_purge(self) -> int:
        """Hard-delete soft-deleted tasks whose retention window has expired."""
        result = await self.session.execute(
            delete(Task).where(
                Task.is_deleted.is_(True),
                Task.deleted_auto_at.is_not(None),
                Task.deleted_auto_at <= func.now(),
            )
        )
        await self.session.flush()
        return cast("CursorResult[Any]", result).rowcount


def get_task_dao(session: AsyncSession = Depends(get_db_session)) -> TaskDAO:
    """Dependency to get TaskDAO instance."""

    return TaskDAO(session)
