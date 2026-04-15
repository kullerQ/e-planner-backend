from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from e_planner_backend.db.base import Base, TimestampMixin
from e_planner_backend.enums import TaskPriority, TaskStatus

if TYPE_CHECKING:
    from e_planner_backend.db.models.task_group import TaskGroup
    from e_planner_backend.db.models.task_tag import TaskTag


class Task(Base, TimestampMixin):
    """Application task."""

    __tablename__ = "tasks"
    __table_args__ = (
        Index("ix_tasks_user_id_deleted_at", "user_id", "deleted_at"),
        Index("ix_tasks_user_id_group_id", "user_id", "group_id"),
        Index("ix_tasks_user_id_status", "user_id", "status"),
        Index("ix_tasks_deleted_auto_at", "deleted_auto_at"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    group_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("task_groups.id", ondelete="SET NULL"),
        nullable=True,
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text(), nullable=True)
    status: Mapped[TaskStatus] = mapped_column(
        String(50), nullable=False, default=TaskStatus.TODO
    )
    priority: Mapped[TaskPriority] = mapped_column(
        String(50), nullable=False, default=TaskPriority.MEDIUM
    )
    color_hex: Mapped[str | None] = mapped_column(String(7), nullable=True)
    color_inherited: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False
    )
    due_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    is_deleted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    deleted_auto_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    task_tags: Mapped[list[TaskTag]] = relationship("TaskTag", back_populates="task")
    group: Mapped[TaskGroup | None] = relationship("TaskGroup")
