from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.tag import Tag
from e_planner_backend.db.models.task import Task


async def test_get_tags_returns_all_user_tags(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_tags: list[Tag],
) -> None:
    """Verify tags endpoint returns all tags for current user.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_tags: Seeded tags for the first user.
    """
    response = await client.get("/api/tags", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    returned_ids = {item["id"] for item in response.json()}
    assert all(str(tag.id) in returned_ids for tag in first_user_tags)


async def test_get_tags_excludes_other_users(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tag: Tag,
) -> None:
    """Verify tags endpoint excludes other users' tags.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tag: Seeded tag belonging to the second user.
    """
    response = await client.get("/api/tags", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert str(second_user_tag.id) not in {item["id"] for item in response.json()}


async def test_get_tags_empty_returns_empty_array(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify empty tags result returns an empty array.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.get("/api/tags", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


async def test_create_valid_tag(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify valid tag creation succeeds.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        "/api/tags", headers=auth_headers, json={"name": "new-tag"}
    )
    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["name"] == "new-tag"


async def test_create_duplicate_tag_same_user_returns_409(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_tags: list[Tag],
) -> None:
    """Verify duplicate tag for same user returns 409.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_tags: Seeded tags for the first user.
    """
    response = await client.post(
        "/api/tags",
        headers=auth_headers,
        json={"name": first_user_tags[0].name},
    )
    assert response.status_code == status.HTTP_409_CONFLICT


async def test_create_same_name_as_other_user_tag_is_allowed(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tag: Tag,
) -> None:
    """Verify same tag name as another user is allowed.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tag: Seeded tag belonging to the second user.
    """
    response = await client.post(
        "/api/tags",
        headers=auth_headers,
        json={"name": second_user_tag.name},
    )
    assert response.status_code == status.HTTP_201_CREATED


async def test_create_tag_missing_name_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify tag creation without name returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post("/api/tags", headers=auth_headers, json={})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_create_tag_name_over_50_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify tag names longer than 50 chars return 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        "/api/tags",
        headers=auth_headers,
        json={"name": "x" * 51},
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_rename_tag(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_tags: list[Tag],
) -> None:
    """Verify tag rename updates the tag name.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_tags: Seeded tags for the first user.
    """
    response = await client.patch(
        f"/api/tags/{first_user_tags[0].id}",
        headers=auth_headers,
        json={"name": "renamed-tag"},
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["name"] == "renamed-tag"


async def test_rename_tag_to_existing_name_returns_409(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_tags: list[Tag],
) -> None:
    """Verify renaming tag to existing name returns 409.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_tags: Seeded tags for the first user.
    """
    response = await client.patch(
        f"/api/tags/{first_user_tags[0].id}",
        headers=auth_headers,
        json={"name": first_user_tags[1].name},
    )
    assert response.status_code == status.HTTP_409_CONFLICT


async def test_rename_tag_to_same_name_noop(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_tags: list[Tag],
) -> None:
    """Verify renaming tag to same name is accepted.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_tags: Seeded tags for the first user.
    """
    response = await client.patch(
        f"/api/tags/{first_user_tags[0].id}",
        headers=auth_headers,
        json={"name": first_user_tags[0].name},
    )
    assert response.status_code == status.HTTP_200_OK


async def test_rename_other_user_tag_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tag: Tag,
) -> None:
    """Verify renaming another user's tag returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tag: Seeded tag belonging to the second user.
    """
    response = await client.patch(
        f"/api/tags/{second_user_tag.id}",
        headers=auth_headers,
        json={"name": "forbidden"},
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == "Tag not found"


async def test_delete_tag_returns_204(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_tags: list[Tag],
) -> None:
    """Verify deleting owned tag returns 204.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_tags: Seeded tags for the first user.
    """
    response = await client.delete(
        f"/api/tags/{first_user_tags[0].id}", headers=auth_headers
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_delete_tag_cascades_task_tags(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_tags: list[Tag],
    first_user_task_with_tags: Task,
) -> None:
    """Verify deleting tag removes tag relations without error.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_tags: Seeded tags for the first user.
    :param first_user_task_with_tags: Task with both tags attached.
    """
    response = await client.delete(
        f"/api/tags/{first_user_tags[1].id}", headers=auth_headers
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_delete_other_user_tag_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tag: Tag,
) -> None:
    """Verify deleting another user's tag returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tag: Seeded tag belonging to the second user.
    """
    response = await client.delete(
        f"/api/tags/{second_user_tag.id}", headers=auth_headers
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == "Tag not found"
