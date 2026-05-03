import uuid
from collections.abc import Sequence
from typing import Any, ClassVar, cast

from fastapi import Depends
from sqlalchemy import delete, func, select
from sqlalchemy.engine import CursorResult
from sqlalchemy.ext.asyncio import AsyncSession

from e_planner_backend.db.dao.base import BaseDAO
from e_planner_backend.db.dao.task import TaskDAO
from e_planner_backend.db.dependencies import get_db_session
from e_planner_backend.db.models.task_group import TaskGroup


class TaskGroupDAO(BaseDAO[TaskGroup]):
    """Data Access Object for TaskGroup model."""

    UPDATABLE_FIELDS: ClassVar[frozenset[str]] = frozenset({"name", "color_hex"})

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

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

    async def delete(self, task_group: TaskGroup, cascade: bool = False) -> None:
        """
        Delete a task group.

        Ungroup tasks if cascade is False (default).
        Soft delete tasks if cascade is True.
        """
        if task_group is None:
            return
        if cascade:
            task_dao = TaskDAO(self.session)
            await task_dao.soft_delete_by_group(task_group.user_id, task_group.id)
        await self.session.delete(task_group)
        await self.session.flush()

    async def bulk_delete(
        self, user_id: uuid.UUID, group_ids: list[uuid.UUID], cascade: bool = False
    ) -> int:
        """
        Delete multiple groups. Returns count of affected rows.

        Ungroup tasks if cascade is False (default).
        Soft delete tasks if cascade is True.
        """
        if not group_ids:
            return 0
        if cascade:
            task_dao = TaskDAO(self.session)
            for group_id in group_ids:
                await task_dao.soft_delete_by_group(user_id, group_id)
        result = await self.session.execute(
            delete(TaskGroup).where(
                TaskGroup.user_id == user_id, TaskGroup.id.in_(group_ids)
            )
        )
        await self.session.flush()
        return cast("CursorResult[Any]", result).rowcount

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
