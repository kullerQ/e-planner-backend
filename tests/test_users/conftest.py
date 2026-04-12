"""Fixtures for users endpoint tests."""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from e_planner_backend.db.models.user import User
from e_planner_backend.services.security import hash_password


@pytest.fixture
async def second_registered_user(dbsession: AsyncSession) -> User:
    """Insert a second user directly into the DB for conflict/taken-email scenarios."""
    user = User(
        name="second_user",
        email="second@example.com",
        hashed_password=hash_password("test_password"),
    )
    dbsession.add(user)
    await dbsession.flush()
    return user
