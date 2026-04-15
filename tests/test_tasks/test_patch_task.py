from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.tag import Tag
from e_planner_backend.db.models.task import Task
from e_planner_backend.db.models.task_group import TaskGroup


async def test_patch_title_only_keeps_other_fields_unchanged(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify title-only patch does not change unrelated fields.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    source = first_user_active_tasks[0]
    task_id = str(source.id)
    before_response = await client.get(f"/api/tasks/{task_id}", headers=auth_headers)
    assert before_response.status_code == status.HTTP_200_OK
    before_data = before_response.json()

    response = await client.patch(
        f"/api/tasks/{task_id}",
        headers=auth_headers,
        json={"title": "Renamed title"},
    )

    assert response.status_code == status.HTTP_200_OK
    after_data = response.json()
    assert after_data["title"] == "Renamed title"
    assert after_data["id"] == before_data["id"]
    assert after_data["groupId"] == before_data["groupId"]
    assert after_data["status"] == before_data["status"]
    assert after_data["priority"] == before_data["priority"]
    assert after_data["notes"] == before_data["notes"]
    assert after_data["dueDate"] == before_data["dueDate"]
    assert after_data["completedAt"] == before_data["completedAt"]
    assert after_data["deletedAt"] == before_data["deletedAt"]
    assert after_data["deletedAutoAt"] == before_data["deletedAutoAt"]
    assert after_data["tags"] == before_data["tags"]


async def test_set_status_completed_sets_completed_at(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify setting status to completed populates completedAt.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_active_tasks[0].id}",
        headers=auth_headers,
        json={"status": "completed"},
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["completedAt"] is not None


async def test_set_status_from_completed_to_todo_clears_completed_at(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify switching completed task back to todo clears completedAt.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    task_id = str(first_user_active_tasks[0].id)
    await client.patch(
        f"/api/tasks/{task_id}",
        headers=auth_headers,
        json={"status": "completed"},
    )
    response = await client.patch(
        f"/api/tasks/{task_id}",
        headers=auth_headers,
        json={"status": "todo"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["completedAt"] is None


async def test_set_status_in_progress_keeps_completed_at_null(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify non-completed status keeps completedAt null.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_active_tasks[1].id}",
        headers=auth_headers,
        json={"status": "in_progress"},
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["completedAt"] is None


async def test_set_group_id_null_ungroups_task(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify setting groupId to null ungroups the task.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_active_tasks[0].id}",
        headers=auth_headers,
        json={"groupId": None},
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["groupId"] is None


async def test_set_tag_ids_empty_clears_task_tags(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_task_with_tags: Task,
) -> None:
    """Verify setting empty tagIds removes all tags from the task.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_task_with_tags: Seeded task with tag associations.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_task_with_tags.id}",
        headers=auth_headers,
        json={"tagIds": []},
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["tags"] == []


async def test_set_tag_ids_replaces_existing_tags(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_task_with_tags: Task,
    first_user_tags: list[Tag],
) -> None:
    """Verify setting tagIds replaces existing task tags.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_task_with_tags: Seeded task with tag associations.
    :param first_user_tags: Seeded tags for the first user.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_task_with_tags.id}",
        headers=auth_headers,
        json={"tagIds": [str(first_user_tags[1].id)]},
    )
    assert response.status_code == status.HTTP_200_OK
    assert [tag["id"] for tag in response.json()["tags"]] == [
        str(first_user_tags[1].id)
    ]


async def test_patch_with_other_user_group_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
    second_user_group: TaskGroup,
) -> None:
    """Verify patch with foreign group id returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    :param second_user_group: Seeded task group belonging to the second user.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_active_tasks[0].id}",
        headers=auth_headers,
        json={"groupId": str(second_user_group.id)},
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_patch_other_user_task_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tasks: list[Task],
) -> None:
    """Verify patching another user's task returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tasks: Seeded tasks belonging to the second user.
    """
    response = await client.patch(
        f"/api/tasks/{second_user_tasks[0].id}",
        headers=auth_headers,
        json={"title": "Forbidden"},
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_empty_patch_is_no_op(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify empty patch body is accepted as no-op.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.patch(
        f"/api/tasks/{first_user_active_tasks[0].id}",
        headers=auth_headers,
        json={},
    )
    assert response.status_code == status.HTTP_200_OK


async def test_patch_completed_at_directly_is_ignored(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify direct completedAt patch input is ignored.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    task_id = str(first_user_active_tasks[1].id)
    response = await client.patch(
        f"/api/tasks/{task_id}",
        headers=auth_headers,
        json={"completedAt": "2024-01-01T00:00:00Z"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["completedAt"] is None
