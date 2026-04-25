from datetime import UTC, datetime, timedelta

from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from e_planner_backend.db.models.task import Task
from e_planner_backend.db.models.user import User
from e_planner_backend.enums import TaskPriority, TaskStatus

JOB_PATH = "/api/jobs/purge-deleted-tasks"


async def test_job_hard_deletes_tasks_with_deleted_auto_at_due(
    client: AsyncClient,
    auth_headers: dict[str, str],
    dbsession: AsyncSession,
    registered_user: User,
) -> None:
    """Verify purge job removes tasks due for hard deletion.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param dbsession: Async DB session used for setup checks.
    :param registered_user: Seeded first user instance.
    """
    due_task = Task(
        user_id=registered_user.id,
        title="due for purge",
        status=TaskStatus.TODO,
        priority=TaskPriority.MEDIUM,
        is_deleted=True,
        deleted_at=datetime.now(UTC) - timedelta(days=10),
        deleted_auto_at=datetime.now(UTC) - timedelta(seconds=5),
    )
    dbsession.add(due_task)
    await dbsession.flush()

    response = await client.post(JOB_PATH, headers=auth_headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT

    found = await dbsession.scalar(select(Task).where(Task.id == due_task.id))
    assert found is None


async def test_job_preserves_tasks_not_due_for_purge(
    client: AsyncClient,
    auth_headers: dict[str, str],
    dbsession: AsyncSession,
    registered_user: User,
) -> None:
    """Verify purge job keeps deleted tasks not yet due.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param dbsession: Async DB session used for setup checks.
    :param registered_user: Seeded first user instance.
    """
    future_task = Task(
        user_id=registered_user.id,
        title="not yet due",
        status=TaskStatus.TODO,
        priority=TaskPriority.MEDIUM,
        is_deleted=True,
        deleted_at=datetime.now(UTC) - timedelta(days=1),
        deleted_auto_at=datetime.now(UTC) + timedelta(days=2),
    )
    dbsession.add(future_task)
    await dbsession.flush()

    response = await client.post(JOB_PATH, headers=auth_headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT

    found = await dbsession.scalar(select(Task).where(Task.id == future_task.id))
    assert found is not None


async def test_job_never_purges_active_tasks(
    client: AsyncClient,
    auth_headers: dict[str, str],
    dbsession: AsyncSession,
    registered_user: User,
) -> None:
    """Verify purge job never removes active tasks.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param dbsession: Async DB session used for setup checks.
    :param registered_user: Seeded first user instance.
    """
    active_task = Task(
        user_id=registered_user.id,
        title="active task",
        status=TaskStatus.IN_PROGRESS,
        priority=TaskPriority.HIGH,
        deleted_at=None,
        deleted_auto_at=datetime.now(UTC) - timedelta(days=300),
    )
    dbsession.add(active_task)
    await dbsession.flush()

    response = await client.post(JOB_PATH, headers=auth_headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT

    found = await dbsession.scalar(select(Task).where(Task.id == active_task.id))
    assert found is not None


async def test_job_uses_own_async_sessionlocal(
    client: AsyncClient,
    auth_headers: dict[str, str],
    dbsession: AsyncSession,
    registered_user: User,
) -> None:
    """Verify purge job executes without request-session conflicts.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param dbsession: Async DB session used for setup checks.
    :param registered_user: Seeded first user instance.
    """
    task = Task(
        user_id=registered_user.id,
        title="session-isolation",
        status=TaskStatus.TODO,
        priority=TaskPriority.LOW,
        is_deleted=True,
        deleted_at=datetime.now(UTC) - timedelta(days=8),
        deleted_auto_at=datetime.now(UTC) - timedelta(hours=1),
    )
    dbsession.add(task)
    await dbsession.flush()

    response = await client.post(JOB_PATH, headers=auth_headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
