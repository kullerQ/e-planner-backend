from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from e_planner_backend.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from e_planner_backend.db.models.task_tag import TaskTag


class Tag(Base, TimestampMixin):
    """Application tag."""

    __tablename__ = "tags"
    __table_args__ = (UniqueConstraint("user_id", "name"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    task_tags: Mapped[list[TaskTag]] = relationship(
        "TaskTag", back_populates="tag", cascade="all, delete-orphan"
    )
