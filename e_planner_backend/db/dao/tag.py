import uuid
from collections.abc import Sequence
from typing import Any, ClassVar

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from e_planner_backend.db.dao.base import BaseDAO
from e_planner_backend.db.dependencies import get_db_session
from e_planner_backend.db.models.tag import Tag
from e_planner_backend.db.models.task_tag import TaskTag


class TagDAO(BaseDAO[Tag]):
    """Data Access Object for Tag model."""

    UPDATABLE_FIELDS: ClassVar[frozenset[str]] = frozenset({"name"})

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)

    async def get_by_id(self, user_id: uuid.UUID, tag_id: uuid.UUID) -> Tag | None:
        """Get tag by ID."""

        result = await self.session.execute(
            select(Tag).where(Tag.user_id == user_id, Tag.id == tag_id)
        )
        return result.scalar_one_or_none()

    async def get_all_by_user_id(
        self, user_id: uuid.UUID, for_update: bool = False
    ) -> Sequence[Tag]:
        """Get all tags for a user."""

        stmt = select(Tag).where(Tag.user_id == user_id)

        if for_update:
            stmt = stmt.with_for_update()
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_all_by_task_id(
        self, user_id: uuid.UUID, task_id: uuid.UUID
    ) -> Sequence[Tag]:
        """Get all tags for a task."""
        stmt = (
            select(Tag)
            .join(TaskTag)
            .where(TaskTag.task_id == task_id, Tag.user_id == user_id)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_by_task_ids(
        self, user_id: uuid.UUID, task_ids: Sequence[uuid.UUID]
    ) -> dict[uuid.UUID, list[Tag]]:
        """Return a mapping of {task_id: [Tag, ...]} for multiple tasks in one query."""
        if not task_ids:
            return {}
        stmt = (
            select(TaskTag.task_id, Tag)
            .join(Tag, Tag.id == TaskTag.tag_id)
            .where(TaskTag.task_id.in_(task_ids), Tag.user_id == user_id)
        )
        result = await self.session.execute(stmt)
        mapping: dict[uuid.UUID, list[Tag]] = {task_id: [] for task_id in task_ids}
        for task_id, tag in result.all():
            mapping[task_id].append(tag)
        return mapping

    async def create(self, user_id: uuid.UUID, name: str) -> Tag:
        """Create a new tag."""

        await self._assert_name_unique(user_id, name)

        tag = Tag(user_id=user_id, name=name)
        self.session.add(tag)
        await self.session.flush()
        await self.session.refresh(tag)
        return tag

    async def update(self, obj: Tag, skip_none: bool = True, **kwargs: Any) -> Tag:
        """Update tag fields."""
        if (name := kwargs.get("name")) is not None:
            await self._assert_name_unique(obj.user_id, name, exclude_id=obj.id)

        return await super().update(obj, skip_none=skip_none, **kwargs)

    async def delete(self, tag: Tag) -> None:
        """Delete a tag."""
        if tag:
            await self.session.delete(tag)
            await self.session.flush()

    async def _assert_name_unique(
        self, user_id: uuid.UUID, name: str, exclude_id: uuid.UUID | None = None
    ) -> None:
        """Raise ValueError if a tag with the given name already exists."""
        stmt = select(Tag).where(Tag.user_id == user_id, Tag.name == name)
        if exclude_id is not None:
            stmt = stmt.where(Tag.id != exclude_id)
        result = await self.session.execute(stmt)
        if result.scalar_one_or_none():
            raise ValueError(f"Tag with name '{name}' already exists")


def get_tag_dao(session: AsyncSession = Depends(get_db_session)) -> TagDAO:
    """Dependency to get TagDAO instance."""

    return TagDAO(session)
