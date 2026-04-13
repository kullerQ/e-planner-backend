from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from e_planner_backend.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from e_planner_backend.db.models.tag import Tag
    from e_planner_backend.db.models.task import Task


class TaskTag(Base, TimestampMixin):
    """Task tag association."""

    __tablename__ = "task_tags"
    __table_args__ = (UniqueConstraint("task_id", "tag_id"),)

    task_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tasks.id", ondelete="CASCADE"),
        nullable=False,
    )
    tag_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tags.id", ondelete="CASCADE"),
        nullable=False,
    )

    task: Mapped[Task] = relationship("Task", back_populates="task_tags")
    tag: Mapped[Tag] = relationship("Tag", back_populates="task_tags")
