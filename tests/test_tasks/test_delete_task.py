from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.task import Task


async def test_soft_delete_own_task(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify deleting an owned task returns 204.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    task_id = str(first_user_active_tasks[0].id)
    response = await client.delete(f"/api/tasks/{task_id}", headers=auth_headers)

    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_delete_other_user_task_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tasks: list[Task],
) -> None:
    """Verify deleting another user's task returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tasks: Seeded tasks belonging to the second user.
    """
    response = await client.delete(
        f"/api/tasks/{second_user_tasks[0].id}",
        headers=auth_headers,
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_delete_already_deleted_task_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_soft_deleted_task: Task,
) -> None:
    """Verify deleting an already deleted task returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_soft_deleted_task: Seeded deleted task for the first user.
    """
    response = await client.delete(
        f"/api/tasks/{first_user_soft_deleted_task.id}",
        headers=auth_headers,
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND
