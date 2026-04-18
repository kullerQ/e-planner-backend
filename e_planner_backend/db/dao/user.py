import uuid
from typing import Any

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from e_planner_backend.db.dependencies import get_db_session
from e_planner_backend.db.models.user import User


class UserDAO:
    """Data Access Object for User model."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        """Get user by ID."""

        result = await self.session.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        """Get user by email."""

        result = await self.session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def create(self, email: str, hashed_password: str, name: str) -> User:
        """Create a new user."""

        user = User(email=email, hashed_password=hashed_password, name=name)
        self.session.add(user)
        await self.session.flush()
        return user

    async def update(self, user: User, **kwargs: Any) -> User:
        """Update user fields."""
        if user:
            for key, value in kwargs.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            await self.session.flush()
        return user


def get_user_dao(session: AsyncSession = Depends(get_db_session)) -> UserDAO:
    """Dependency to get UserDAO instance."""

    return UserDAO(session)
