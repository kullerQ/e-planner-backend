from datetime import UTC, datetime, timedelta

from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.task import Task


async def test_setting_is_deleted_true_sets_deleted_timestamps(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify deleting a task sets deletion timestamps.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_active_tasks[0].id}",
        headers=auth_headers,
        json={"isDeleted": True},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    deleted_at = datetime.fromisoformat(data["deletedAt"].replace("Z", "+00:00"))
    deleted_auto_at = datetime.fromisoformat(
        data["deletedAutoAt"].replace("Z", "+00:00")
    )
    assert deleted_at <= datetime.now(UTC) + timedelta(seconds=3)
    assert deleted_auto_at >= deleted_at + timedelta(days=7) - timedelta(seconds=3)


async def test_setting_is_deleted_false_clears_deleted_timestamps(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_soft_deleted_task: Task,
) -> None:
    """Verify restoring a deleted task clears deletion timestamps.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_soft_deleted_task: Seeded deleted task for the first user.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_soft_deleted_task.id}",
        headers=auth_headers,
        json={"isDeleted": False},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["deletedAt"] is None
    assert data["deletedAutoAt"] is None


async def test_updating_other_field_on_deleted_task_keeps_deleted_timestamps(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_soft_deleted_task: Task,
) -> None:
    """Verify non-delete updates keep deletion timestamps on deleted tasks.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_soft_deleted_task: Seeded deleted task for the first user.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_soft_deleted_task.id}",
        headers=auth_headers,
        json={"title": "Updated while deleted"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["deletedAt"] is not None
    assert data["deletedAutoAt"] is not None


async def test_updating_other_field_on_active_task_keeps_not_deleted(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify non-delete updates keep active tasks non-deleted.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_active_tasks[1].id}",
        headers=auth_headers,
        json={"title": "Updated active"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["isDeleted"] is False
    assert data["deletedAt"] is None


async def test_setting_deleted_and_completed_sets_both_timestamps(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify setting deleted and completed updates both timestamps.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_active_tasks[0].id}",
        headers=auth_headers,
        json={"isDeleted": True, "status": "completed"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["completedAt"] is not None
    assert data["deletedAt"] is not None
