import copy
from typing import Any

from sqlalchemy import String, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from e_planner_backend.db.base import Base, TimestampMixin

DEFAULT_PREFERENCES = {
    "defaultPriority": "medium",
    "defaultStatus": "todo",
    "weekStartsOn": "monday",
    "dashboardLayout": [],
    "language": "en-US",
}


class User(Base, TimestampMixin):
    """Application user."""

    __tablename__ = "users"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    avatar_url: Mapped[str] = mapped_column(String(2048), nullable=True)
    preferences: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=lambda: copy.deepcopy(DEFAULT_PREFERENCES),
        server_default=text(
            """'{"defaultPriority": "medium", "defaultStatus": "todo","""
            """ "weekStartsOn": "monday", "dashboardLayout": [],"""
            """ "language": "en-US"}'::jsonb"""
        ),
    )
