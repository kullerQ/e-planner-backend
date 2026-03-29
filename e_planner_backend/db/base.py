from sqlalchemy.orm import DeclarativeBase

from e_planner_backend.db.meta import meta


class Base(DeclarativeBase):
    """Base for all models."""

    metadata = meta
