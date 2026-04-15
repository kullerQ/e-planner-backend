"""Fixtures and helpers for security contract tests."""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from e_planner_backend.settings import settings

pytest_plugins = ("tests.fixtures.task_domain",)


@pytest.fixture
def expired_token_for_subject() -> Callable[[str], str]:
    """Return a factory that creates expired JWTs for a given subject."""

    def _create(subject: str) -> str:
        payload = {
            "sub": subject,
            "exp": datetime.now(UTC) - timedelta(minutes=1),
            "type": "access",
        }
        return jwt.encode(
            payload,
            settings.auth.JWT_SECRET_KEY,
            algorithm=settings.auth.JWT_ALGORITHM,
        )

    return _create
