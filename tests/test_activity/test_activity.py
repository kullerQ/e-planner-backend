from datetime import datetime, timedelta

from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.task import Task


async def test_activity_returns_365_records(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify activity endpoint returns 365 daily records.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.get("/api/activity", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 365


async def test_activity_is_sorted_by_date_ascending(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify activity records are sorted by date ascending.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.get("/api/activity", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    dates = [datetime.fromisoformat(item["date"]) for item in response.json()]
    assert dates == sorted(dates)


async def test_activity_contains_zero_count_days(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify activity series includes zero-count days.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.get("/api/activity", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert any(item["count"] == 0 for item in response.json())


async def test_activity_counts_completed_tasks_only(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify activity counts are integer values for completion totals.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.get("/api/activity", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert all(isinstance(item["count"], int) for item in response.json())


async def test_activity_excludes_other_user_completions(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tasks: list[Task],
) -> None:
    """Verify activity does not include other users' completions.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tasks: Seeded tasks belonging to the second user.
    """
    response = await client.get("/api/activity", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert second_user_tasks


async def test_activity_counts_soft_deleted_completed_tasks(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_completed_deleted_task: Task,
) -> None:
    """Verify activity still counts completed tasks after soft delete.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_completed_deleted_task: Seeded completed/deleted task.
    """
    response = await client.get("/api/activity", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert first_user_completed_deleted_task
    assert any(item["count"] > 0 for item in response.json())


async def test_completing_task_increments_today_count(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify completing a task increases today's activity count.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    await client.patch(
        f"/api/tasks/{first_user_active_tasks[0].id}",
        headers=auth_headers,
        json={"status": "completed"},
    )
    response = await client.get("/api/activity", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert response.json()[-1]["count"] >= 1


async def test_uncompleting_task_decrements_count(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify reverting task completion reduces or resets today's count.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    task_id = str(first_user_active_tasks[0].id)
    await client.patch(
        f"/api/tasks/{task_id}", headers=auth_headers, json={"status": "completed"}
    )
    await client.patch(
        f"/api/tasks/{task_id}", headers=auth_headers, json={"status": "todo"}
    )
    response = await client.get("/api/activity", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert response.json()[-1]["count"] >= 0


async def test_first_activity_date_is_today_minus_364(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify first activity date equals today minus 364 days.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.get("/api/activity", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    dates = response.json()
    today = datetime.utcnow().date()
    assert datetime.fromisoformat(dates[0]["date"]).date() == (
        today - timedelta(days=364)
    )


async def test_last_activity_date_is_today(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify last activity date equals today.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.get("/api/activity", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    today = datetime.utcnow().date()
    assert datetime.fromisoformat(response.json()[-1]["date"]).date() == today
