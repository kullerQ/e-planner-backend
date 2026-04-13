import uuid

from sqlalchemy import ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from e_planner_backend.db.base import Base, TimestampMixin


class TaskGroup(Base, TimestampMixin):
    """Application task group."""

    __tablename__ = "task_groups"
    __table_args__ = (Index("ix_task_groups_user_id_order", "user_id", "order"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    color_hex: Mapped[str] = mapped_column(String(7), nullable=False)
    order: Mapped[int] = mapped_column(Integer, nullable=False)
