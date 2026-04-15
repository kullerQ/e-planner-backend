from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.tag import Tag
from e_planner_backend.db.models.task_group import TaskGroup

TASKS_PATH = "/api/tasks"


async def test_create_task_with_minimal_body(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify minimal task creation applies defaults.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        TASKS_PATH, headers=auth_headers, json={"title": "Minimal"}
    )

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["status"] == "todo"
    assert data["priority"] == "medium"
    assert data["notes"] is None
    assert data["tags"] == []


async def test_create_task_with_full_body(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
    first_user_tags: list[Tag],
) -> None:
    """Verify full task payload persists requested fields.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    :param first_user_tags: Seeded tags for the first user.
    """
    payload = {
        "title": "Full payload",
        "notes": "- [ ] Item",
        "status": "in_progress",
        "priority": "high",
        "colorHex": "#22AA66",
        "dueDate": "2025-01-10",
        "groupId": str(first_user_groups[0].id),
        "tagIds": [str(first_user_tags[0].id), str(first_user_tags[1].id)],
    }
    response = await client.post(TASKS_PATH, headers=auth_headers, json=payload)

    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["groupId"] == payload["groupId"]
    assert len(data["tags"]) == 2


async def test_create_completed_task_sets_completed_at(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify creating completed task sets completedAt.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        TASKS_PATH,
        headers=auth_headers,
        json={"title": "Done", "status": "completed"},
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["completedAt"] is not None


async def test_create_task_with_other_user_group_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_group: TaskGroup,
) -> None:
    """Verify creation with foreign group id returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_group: Seeded task group belonging to the second user.
    """
    response = await client.post(
        TASKS_PATH,
        headers=auth_headers,
        json={"title": "Wrong group", "groupId": str(second_user_group.id)},
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_create_task_with_missing_group_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify creation with non-existent group id returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        TASKS_PATH,
        headers=auth_headers,
        json={
            "title": "Missing group",
            "groupId": "00000000-0000-0000-0000-000000000001",
        },
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_create_task_with_other_user_tag_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tag: Tag,
) -> None:
    """Verify creation with foreign tag id returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tag: Seeded tag belonging to the second user.
    """
    response = await client.post(
        TASKS_PATH,
        headers=auth_headers,
        json={"title": "Wrong tag", "tagIds": [str(second_user_tag.id)]},
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_missing_title_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify creation without title returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(TASKS_PATH, headers=auth_headers, json={})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_title_over_500_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify title length over 500 characters returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        TASKS_PATH,
        headers=auth_headers,
        json={"title": "x" * 501},
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_invalid_status_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify invalid status value returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        TASKS_PATH,
        headers=auth_headers,
        json={"title": "Bad status", "status": "not_real"},
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_invalid_color_hex_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify invalid colorHex value returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        TASKS_PATH,
        headers=auth_headers,
        json={"title": "Bad color", "colorHex": "red"},
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_completed_at_request_field_is_ignored(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify client-supplied completedAt is ignored on create.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    requested_completed_at = "2024-01-01T00:00:00Z"
    response = await client.post(
        TASKS_PATH,
        headers=auth_headers,
        json={
            "title": "Client completedAt should be ignored",
            "completedAt": requested_completed_at,
        },
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["completedAt"] != requested_completed_at
