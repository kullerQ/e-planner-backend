"""Global shared fixtures for backend test suite."""

import asyncio
from collections.abc import AsyncGenerator
from pathlib import Path
from typing import Any

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from e_planner_backend.db.dependencies import (
    get_db_session,
    get_db_session_factory,
)
from e_planner_backend.db.models.user import User
from e_planner_backend.db.utils import create_database, drop_database
from e_planner_backend.services.auth import create_access_token
from e_planner_backend.services.security import hash_password
from e_planner_backend.settings import settings
from e_planner_backend.web.application import get_app

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_ALEMBIC_INI_PATH = _PROJECT_ROOT / "alembic.ini"


def _run_alembic_upgrade() -> None:
    """Run Alembic migrations to ``head`` against the test database."""
    alembic_cfg = Config(str(_ALEMBIC_INI_PATH))
    alembic_cfg.set_main_option(
        "script_location",
        str(_PROJECT_ROOT / "e_planner_backend" / "db" / "migrations"),
    )
    command.upgrade(alembic_cfg, "head")


pytest_plugins = ("tests.fixtures.task_domain",)


@pytest.fixture(scope="session")
def anyio_backend() -> str:
    """
    Backend for anyio pytest plugin.

    :return: backend name.
    """
    return "asyncio"


@pytest.fixture(scope="session")
async def _engine(anyio_backend: Any) -> AsyncGenerator[AsyncEngine]:
    """
    Create engine and databases.

    :yield: new engine.
    """
    from e_planner_backend.db.models import load_all_models

    load_all_models()

    await create_database()

    # Run Alembic migrations so triggers and any non-metadata DDL are applied.
    # Alembic env.py drives its own asyncio.run(), so execute it in a worker
    # thread to avoid nesting event loops with the pytest-asyncio loop.
    await asyncio.to_thread(_run_alembic_upgrade)

    engine = create_async_engine(str(settings.db_url))

    try:
        yield engine
    finally:
        await engine.dispose()
        await drop_database()


@pytest.fixture
async def _dbconnection(
    _engine: AsyncEngine,
) -> AsyncGenerator[AsyncConnection]:
    """
    Yield a transaction-scoped connection shared across the test.

    The outer transaction is rolled back after the test completes, undoing
    every change made by both request- and job-scoped sessions opened on
    top of it.

    :param _engine: current engine.
    :yields: async connection with an open outer transaction.
    """
    connection = await _engine.connect()
    trans = await connection.begin()
    try:
        yield connection
    finally:
        await trans.rollback()
        await connection.close()


@pytest.fixture
async def dbsession(
    _dbconnection: AsyncConnection,
) -> AsyncGenerator[AsyncSession]:
    """
    Get a request-scoped session bound to the shared test connection.

    :param _dbconnection: shared connection wrapping the test transaction.
    :yields: async session.
    """
    session_maker = async_sessionmaker(
        _dbconnection,
        expire_on_commit=False,
    )
    session = session_maker()

    try:
        yield session
    finally:
        await session.close()


@pytest.fixture
def fastapi_app(
    dbsession: AsyncSession,
    _dbconnection: AsyncConnection,
) -> FastAPI:
    """
    Fixture for creating FastAPI app.

    :return: fastapi app with mocked dependencies.
    """
    application = get_app()
    application.dependency_overrides[get_db_session] = lambda: dbsession

    job_session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
        _dbconnection,
        expire_on_commit=False,
    )
    application.dependency_overrides[get_db_session_factory] = lambda: (
        job_session_factory
    )
    return application


@pytest.fixture
async def client(
    fastapi_app: FastAPI, anyio_backend: Any
) -> AsyncGenerator[AsyncClient]:
    """
    Fixture that creates client for requesting server.

    :param fastapi_app: the application.
    :yield: client for the app.
    """
    async with AsyncClient(
        transport=ASGITransport(fastapi_app), base_url="http://test", timeout=2.0
    ) as ac:
        yield ac


@pytest.fixture
async def registered_user(dbsession: AsyncSession) -> User:
    """Insert a user directly into the DB — no register endpoint involved."""
    user = User(
        name="test_user",
        email="test@example.com",
        hashed_password=hash_password("test_password"),
    )
    dbsession.add(user)
    await dbsession.flush()
    return user


@pytest.fixture
def user_token(registered_user: User) -> str:
    """Generate a valid JWT for the registered user — no login endpoint involved."""
    return create_access_token(str(registered_user.id))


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


@pytest.fixture
def second_user_token(second_registered_user: User) -> str:
    """Generate a valid JWT for the second registered user."""
    return create_access_token(str(second_registered_user.id))
