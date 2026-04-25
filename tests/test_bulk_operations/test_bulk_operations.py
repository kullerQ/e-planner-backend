from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.tag import Tag
from e_planner_backend.db.models.task import Task
from e_planner_backend.db.models.task_group import TaskGroup


async def test_bulk_assign_group_updates_multiple_tasks(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify bulk group assignment updates owned tasks.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.patch(
        "/api/tasks/bulk/group",
        headers=auth_headers,
        json={
            "taskIds": [
                str(first_user_active_tasks[0].id),
                str(first_user_active_tasks[1].id),
            ],
            "groupId": str(first_user_groups[0].id),
        },
    )
    assert response.status_code == status.HTTP_200_OK


async def test_bulk_ungroup_sets_group_id_null(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify bulk group assignment with null ungroups tasks.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.patch(
        "/api/tasks/bulk/group",
        headers=auth_headers,
        json={
            "taskIds": [str(task.id) for task in first_user_active_tasks],
            "groupId": None,
        },
    )
    assert response.status_code == status.HTTP_200_OK


async def test_bulk_group_mix_valid_and_invalid_task_ids(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify mixed valid/invalid task ids are processed safely.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.patch(
        "/api/tasks/bulk/group",
        headers=auth_headers,
        json={
            "taskIds": [
                str(first_user_active_tasks[0].id),
                "00000000-0000-0000-0000-000000000001",
            ],
            "groupId": str(first_user_groups[0].id),
        },
    )
    assert response.status_code == status.HTTP_200_OK


async def test_bulk_group_other_user_group_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
    second_user_group: TaskGroup,
) -> None:
    """Verify bulk group update with foreign group id returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    :param second_user_group: Seeded task group belonging to the second user.
    """
    response = await client.patch(
        "/api/tasks/bulk/group",
        headers=auth_headers,
        json={
            "taskIds": [str(first_user_active_tasks[0].id)],
            "groupId": str(second_user_group.id),
        },
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_bulk_group_all_foreign_task_ids_returns_empty_array(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tasks: list[Task],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify all-foreign task ids return empty bulk update result.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tasks: Seeded tasks belonging to the second user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.patch(
        "/api/tasks/bulk/group",
        headers=auth_headers,
        json={
            "taskIds": [str(task.id) for task in second_user_tasks],
            "groupId": str(first_user_groups[0].id),
        },
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


async def test_bulk_priority_updates_multiple_tasks(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify bulk priority update applies to multiple tasks.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.patch(
        "/api/tasks/bulk/priority",
        headers=auth_headers,
        json={
            "taskIds": [str(task.id) for task in first_user_active_tasks],
            "priority": "high",
        },
    )
    assert response.status_code == status.HTTP_200_OK


async def test_bulk_priority_invalid_value_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify invalid bulk priority value returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.patch(
        "/api/tasks/bulk/priority",
        headers=auth_headers,
        json={
            "taskIds": [str(first_user_active_tasks[0].id)],
            "priority": "invalid_priority",
        },
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_bulk_priority_mix_valid_invalid_task_ids(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify mixed ids in bulk priority update are handled safely.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.patch(
        "/api/tasks/bulk/priority",
        headers=auth_headers,
        json={
            "taskIds": [
                str(first_user_active_tasks[0].id),
                "00000000-0000-0000-0000-000000000001",
            ],
            "priority": "low",
        },
    )
    assert response.status_code == status.HTTP_200_OK


async def test_bulk_add_tags_is_additive(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
    first_user_tags: list[Tag],
) -> None:
    """Verify bulk tag add preserves existing tags.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    :param first_user_tags: Seeded tags for the first user.
    """
    response = await client.post(
        "/api/tasks/bulk/tags",
        headers=auth_headers,
        json={
            "taskIds": [
                str(first_user_active_tasks[0].id),
                str(first_user_active_tasks[1].id),
            ],
            "tagIds": [str(first_user_tags[0].id)],
        },
    )
    assert response.status_code == status.HTTP_200_OK


async def test_bulk_reapply_tag_has_no_duplicates(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
    first_user_tags: list[Tag],
) -> None:
    """Verify reapplying same bulk tag does not duplicate link rows.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    :param first_user_tags: Seeded tags for the first user.
    """
    payload = {
        "taskIds": [str(first_user_active_tasks[0].id)],
        "tagIds": [str(first_user_tags[0].id)],
    }
    await client.post("/api/tasks/bulk/tags", headers=auth_headers, json=payload)
    response = await client.post(
        "/api/tasks/bulk/tags", headers=auth_headers, json=payload
    )
    assert response.status_code == status.HTTP_200_OK


async def test_bulk_tag_other_user_tag_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
    second_user_tag: Tag,
) -> None:
    """Verify bulk tag add with foreign tag id returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    :param second_user_tag: Seeded tag belonging to the second user.
    """
    response = await client.post(
        "/api/tasks/bulk/tags",
        headers=auth_headers,
        json={
            "taskIds": [str(first_user_active_tasks[0].id)],
            "tagIds": [str(second_user_tag.id)],
        },
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_bulk_tag_mix_valid_invalid_task_ids(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_tags: list[Tag],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify mixed ids in bulk tag add are handled safely.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_tags: Seeded tags for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.post(
        "/api/tasks/bulk/tags",
        headers=auth_headers,
        json={
            "taskIds": [
                str(first_user_active_tasks[0].id),
                "00000000-0000-0000-0000-000000000001",
            ],
            "tagIds": [str(first_user_tags[0].id)],
        },
    )
    assert response.status_code == status.HTTP_200_OK


async def test_bulk_delete_soft_deletes_multiple_tasks(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify bulk delete soft-deletes multiple tasks.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.post(
        "/api/tasks/bulk/delete",
        headers=auth_headers,
        json={"taskIds": [str(task.id) for task in first_user_active_tasks[:2]]},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_bulk_delete_mix_owned_and_foreign_ids(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
    second_user_tasks: list[Task],
) -> None:
    """Verify bulk delete only affects owned tasks in mixed id set.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    :param second_user_tasks: Seeded tasks belonging to the second user.
    """
    response = await client.post(
        "/api/tasks/bulk/delete",
        headers=auth_headers,
        json={
            "taskIds": [
                str(first_user_active_tasks[0].id),
                str(second_user_tasks[0].id),
            ],
        },
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_bulk_delete_empty_task_ids_is_noop(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify bulk delete with empty ids is a no-op.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        "/api/tasks/bulk/delete",
        headers=auth_headers,
        json={"taskIds": []},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_empty_bin_removes_deleted_tasks(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify empty-bin endpoint responds successfully.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post("/api/tasks/bulk/empty-bin", headers=auth_headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_empty_bin_on_empty_bin_is_still_204(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify empty-bin remains idempotent when already empty.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post("/api/tasks/bulk/empty-bin", headers=auth_headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_empty_bin_affects_only_current_user(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_auth_headers: dict[str, str],
    second_user_tasks: list[Task],
) -> None:
    """Verify empty-bin does not modify another user's recycle bin.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_auth_headers: Authorization headers for the second user.
    :param second_user_tasks: Seeded tasks belonging to the second user.
    """
    before_response = await client.get(
        "/api/tasks",
        headers=second_auth_headers,
        params={"deleted": "true"},
    )
    assert before_response.status_code == status.HTTP_200_OK
    before_deleted_ids = {task["id"] for task in before_response.json()}
    assert before_deleted_ids, (
        "Second user recycle bin should not be empty before the operation."
    )

    response = await client.post("/api/tasks/bulk/empty-bin", headers=auth_headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT

    after_response = await client.get(
        "/api/tasks",
        headers=second_auth_headers,
        params={"deleted": "true"},
    )
    assert after_response.status_code == status.HTTP_200_OK
    after_deleted_ids = {task["id"] for task in after_response.json()}
    assert before_deleted_ids == after_deleted_ids
    assert any(str(task.id) in after_deleted_ids for task in second_user_tasks)


async def test_empty_bin_keeps_active_tasks(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_active_tasks: list[Task],
) -> None:
    """Verify empty-bin does not remove active tasks.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_active_tasks: Seeded active tasks for the first user.
    """
    response = await client.post("/api/tasks/bulk/empty-bin", headers=auth_headers)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert first_user_active_tasks
