from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.task import Task


async def test_restore_deleted_task(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_soft_deleted_task: Task,
) -> None:
    """Verify restoring a deleted task clears deletion fields.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_soft_deleted_task: Seeded deleted task for the first user.
    """
    response = await client.post(
        f"/api/tasks/{first_user_soft_deleted_task.id}/restore",
        headers=auth_headers,
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["isDeleted"] is False
    assert data["deletedAt"] is None
    assert data["deletedAutoAt"] is None


async def test_restore_active_task_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify restoring an active task returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.post(
        f"/api/tasks/{first_user_active_tasks[0].id}/restore",
        headers=auth_headers,
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_restore_other_user_task_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tasks: list[Task],
) -> None:
    """Verify restoring another user's task returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tasks: Seeded tasks belonging to the second user.
    """
    response = await client.post(
        f"/api/tasks/{second_user_tasks[1].id}/restore",
        headers=auth_headers,
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND
