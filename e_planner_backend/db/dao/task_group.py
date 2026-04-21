import uuid
from collections.abc import Sequence
from typing import Any

from fastapi import Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from e_planner_backend.db.dependencies import get_db_session
from e_planner_backend.db.models.task_group import TaskGroup


class TaskGroupDAO:
    """Data Access Object for TaskGroup model."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(
        self, user_id: uuid.UUID, task_group_id: uuid.UUID
    ) -> TaskGroup | None:
        """Get task group by ID."""

        result = await self.session.execute(
            select(TaskGroup).where(
                TaskGroup.user_id == user_id, TaskGroup.id == task_group_id
            )
        )
        return result.scalar_one_or_none()

    async def get_all_by_user_id(
        self, user_id: uuid.UUID, for_update: bool = False
    ) -> Sequence[TaskGroup]:
        """Get all task groups for a user."""

        stmt = (
            select(TaskGroup)
            .where(TaskGroup.user_id == user_id)
            .order_by(TaskGroup.order.asc())
        )

        if for_update:
            stmt = stmt.with_for_update()
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def create(self, user_id: uuid.UUID, name: str, color_hex: str) -> TaskGroup:
        """Create a new task group."""

        next_order = (
            select(func.coalesce(func.max(TaskGroup.order), -1) + 1)
            .where(TaskGroup.user_id == user_id)
            .scalar_subquery()
        )

        task_group = TaskGroup(
            user_id=user_id,
            name=name,
            color_hex=color_hex,
            order=next_order,
        )
        self.session.add(task_group)
        await self.session.flush()
        await self.session.refresh(task_group, ["order"])
        return task_group

    async def update(self, task_group: TaskGroup, **kwargs: Any) -> TaskGroup:
        """Update task group fields. Skips None values."""
        if task_group:
            for key, value in kwargs.items():
                if hasattr(task_group, key) and value is not None:
                    setattr(task_group, key, value)
            await self.session.flush()
        return task_group

    async def delete(self, task_group: TaskGroup, cascade: bool = False) -> None:
        """
        Delete a task group.

        Ungroup tasks if cascade is False (default).
        Soft delete tasks if cascade is True.
        """
        if task_group:
            if cascade:
                # TODO: Implement task soft deletion strategy
                pass
            await self.session.delete(task_group)
            await self.session.flush()

    async def reorder_groups(
        self, user_id: uuid.UUID, ordered_ids: list[uuid.UUID]
    ) -> list[TaskGroup]:
        """Atomically reorder all groups for a user."""

        current_groups = await self.get_all_by_user_id(user_id, for_update=True)
        current_ids = {g.id for g in current_groups}
        requested_ids = set(ordered_ids)

        if current_ids != requested_ids:
            raise ValueError("ordered_ids must contain exactly all user groups")

        order_by_id = {gid: i for i, gid in enumerate(ordered_ids)}

        for g in current_groups:
            g.order = order_by_id[g.id]
        await self.session.flush()

        return sorted(current_groups, key=lambda g: g.order)


def get_task_group_dao(session: AsyncSession = Depends(get_db_session)) -> TaskGroupDAO:
    """Dependency to get TaskGroupDAO instance."""

    return TaskGroupDAO(session)
