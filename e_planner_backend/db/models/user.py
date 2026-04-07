import copy
import uuid
from typing import Any

from sqlalchemy import Text, text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from e_planner_backend.db.base import Base, TimestampMixin

DEFAULT_PREFERENCES = {
    "defaultPriority": "medium",
    "defaultStatus": "todo",
    "weekStartsOn": "monday",
    "dashboardLayout": [],
}


class User(Base, TimestampMixin):
    """Application user."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=text("gen_random_uuid()"),
    )
    name: Mapped[str] = mapped_column(Text(), nullable=False)
    email: Mapped[str] = mapped_column(Text(), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(Text(), nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(Text(), nullable=True)
    preferences: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=lambda: copy.deepcopy(DEFAULT_PREFERENCES),
        server_default=text(
            """'{"defaultPriority": "medium", "defaultStatus": "todo","""
            """ "weekStartsOn": "monday", "dashboardLayout": []}'::jsonb"""
        ),
    )
