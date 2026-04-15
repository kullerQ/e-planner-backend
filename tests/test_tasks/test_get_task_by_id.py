from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.task import Task


async def test_get_owned_task_returns_full_object(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify an owned task can be fetched by id.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    task_id = str(first_user_active_tasks[0].id)
    response = await client.get(f"/api/tasks/{task_id}", headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == task_id
    assert data["title"] == first_user_active_tasks[0].title


async def test_get_other_user_task_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tasks: list[Task],
) -> None:
    """Verify requesting another user's task returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tasks: Seeded tasks belonging to the second user.
    """
    response = await client.get(
        f"/api/tasks/{second_user_tasks[0].id}", headers=auth_headers
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_get_non_existent_uuid_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify a non-existent valid UUID returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.get(
        "/api/tasks/00000000-0000-0000-0000-000000000001",
        headers=auth_headers,
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_get_malformed_uuid_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify a malformed UUID path parameter returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.get("/api/tasks/not-a-uuid", headers=auth_headers)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
