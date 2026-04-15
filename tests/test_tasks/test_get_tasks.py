from datetime import date

from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.task import Task
from e_planner_backend.db.models.task_group import TaskGroup

TASKS_PATH = "/api/tasks"


async def test_returns_only_current_user_tasks(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
    second_user_tasks: list[Task],
) -> None:
    """Verify list endpoint returns only current user's tasks.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    :param second_user_tasks: Seeded tasks belonging to the second user.
    """
    response = await client.get(TASKS_PATH, headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    current_user_ids = {str(task.id) for task in first_user_active_tasks}
    foreign_ids = {str(task.id) for task in second_user_tasks}
    assert all(item["id"] in current_user_ids for item in data)
    assert all(item["id"] not in foreign_ids for item in data)


async def test_active_tasks_exclude_soft_deleted_by_default(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_soft_deleted_task: Task,
) -> None:
    """Verify soft-deleted tasks are excluded by default.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_soft_deleted_task: Seeded deleted task for the first user.
    """
    response = await client.get(TASKS_PATH, headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert str(first_user_soft_deleted_task.id) not in {item["id"] for item in data}


async def test_deleted_true_returns_only_soft_deleted_tasks(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
    first_user_soft_deleted_task: Task,
) -> None:
    """Verify deleted=true returns only deleted tasks.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    :param first_user_soft_deleted_task: Seeded deleted task for the first user.
    """
    response = await client.get(
        TASKS_PATH,
        headers=auth_headers,
        params={"deleted": "true"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    active_ids = {str(task.id) for task in first_user_active_tasks}
    assert any(item["id"] == str(first_user_soft_deleted_task.id) for item in data)
    assert all(item["id"] not in active_ids for item in data)


async def test_group_id_filters_tasks(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify groupId filter returns only tasks from that group.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    group_id = str(first_user_groups[0].id)
    response = await client.get(
        TASKS_PATH,
        headers=auth_headers,
        params={"groupId": group_id},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    matching = {
        str(task.id)
        for task in first_user_active_tasks
        if str(task.group_id) == group_id
    }
    non_matching = {str(task.id) for task in first_user_active_tasks} - matching
    assert all(item["id"] in matching for item in data)
    assert all(item["id"] not in non_matching for item in data)


async def test_group_id_null_returns_ungrouped_tasks(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify groupId=null returns only ungrouped tasks.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.get(
        TASKS_PATH,
        headers=auth_headers,
        params={"groupId": "null"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    ungrouped = {
        str(task.id) for task in first_user_active_tasks if task.group_id is None
    }
    grouped = {
        str(task.id) for task in first_user_active_tasks if task.group_id is not None
    }
    assert all(item["id"] in ungrouped for item in data)
    assert all(item["id"] not in grouped for item in data)


async def test_status_filter_in_progress(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify status filter returns only matching status tasks.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.get(
        TASKS_PATH,
        headers=auth_headers,
        params={"status": "in_progress"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    in_progress = {
        str(task.id) for task in first_user_active_tasks if task.status == "in_progress"
    }
    assert all(item["id"] in in_progress for item in data)


async def test_due_before_filter(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify dueBefore filter applies inclusive upper bound.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.get(
        TASKS_PATH,
        headers=auth_headers,
        params={"dueBefore": "2025-01-01"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    expected = {
        str(task.id)
        for task in first_user_active_tasks
        if task.due_date and task.due_date.date() <= date(2025, 1, 1)
    }
    assert all(item["id"] in expected for item in data)


async def test_due_after_filter(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify dueAfter filter applies inclusive lower bound.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.get(
        TASKS_PATH,
        headers=auth_headers,
        params={"dueAfter": "2025-01-01"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    expected = {
        str(task.id)
        for task in first_user_active_tasks
        if task.due_date and task.due_date.date() >= date(2025, 1, 1)
    }
    assert all(item["id"] in expected for item in data)


async def test_response_includes_notes_field(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify list response always includes notes field.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.get(TASKS_PATH, headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    assert all("notes" in task_item for task_item in response.json())


async def test_response_includes_tags_array(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_task_with_tags: Task,
) -> None:
    """Verify list response always includes tags array.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_task_with_tags: Seeded task with tag associations.
    """
    response = await client.get(TASKS_PATH, headers=auth_headers)

    assert response.status_code == status.HTTP_200_OK
    assert all(
        "tags" in task_item and isinstance(task_item["tags"], list)
        for task_item in response.json()
    )


async def test_empty_result_returns_empty_list(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify empty list is returned when no tasks match.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.get(
        TASKS_PATH,
        headers=auth_headers,
        params={"dueAfter": "2035-01-01"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


async def test_other_user_group_filter_returns_empty(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_group: TaskGroup,
) -> None:
    """Verify filtering by another user's group returns empty array.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_group: Seeded task group belonging to the second user.
    """
    response = await client.get(
        TASKS_PATH,
        headers=auth_headers,
        params={"groupId": str(second_user_group.id)},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []
