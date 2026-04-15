from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.task import Task


async def test_deleted_task_absent_from_default_list(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify a deleted task is hidden from the default task list.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    task_id = str(first_user_active_tasks[0].id)
    delete_response = await client.delete(f"/api/tasks/{task_id}", headers=auth_headers)
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT

    response = await client.get("/api/tasks", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert task_id not in {task["id"] for task in response.json()}


async def test_deleted_task_present_in_deleted_true_list(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify a deleted task appears when deleted=true is used.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    task_id = str(first_user_active_tasks[0].id)
    delete_response = await client.delete(f"/api/tasks/{task_id}", headers=auth_headers)
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT

    response = await client.get(
        "/api/tasks",
        headers=auth_headers,
        params={"deleted": "true"},
    )
    assert response.status_code == status.HTTP_200_OK
    assert task_id in {task["id"] for task in response.json()}


async def test_restored_task_reappears_in_active_list(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_soft_deleted_task: Task,
) -> None:
    """Verify a restored task appears again in the active list.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_soft_deleted_task: Seeded deleted task for the first user.
    """
    task_id = str(first_user_soft_deleted_task.id)
    restore_response = await client.post(
        f"/api/tasks/{task_id}/restore",
        headers=auth_headers,
    )
    assert restore_response.status_code == status.HTTP_200_OK

    response = await client.get("/api/tasks", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert task_id in {item["id"] for item in response.json()}
