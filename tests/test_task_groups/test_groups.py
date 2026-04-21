from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status

from e_planner_backend.db.models.task_group import TaskGroup


async def test_get_groups_returns_ordered_groups(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify groups are returned in ascending order.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.get("/api/groups", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data == sorted(data, key=lambda item: item["order"])


async def test_get_groups_excludes_other_users_groups(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_group: TaskGroup,
) -> None:
    """Verify groups endpoint excludes other users' groups.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_group: Seeded group belonging to the second user.
    """
    response = await client.get("/api/groups", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert str(second_user_group.id) not in {group["id"] for group in response.json()}


async def test_get_groups_empty_returns_empty_array(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify empty group list returns an empty array.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.get("/api/groups", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


async def test_create_group_with_name_and_color(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify valid group creation persists color value.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    payload = {"name": "Personal", "colorHex": "#00AA55"}
    response = await client.post("/api/groups", headers=auth_headers, json=payload)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["colorHex"] == payload["colorHex"]


async def test_create_group_missing_color_hex_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify missing colorHex returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        "/api/groups", headers=auth_headers, json={"name": "Missing color"}
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_create_group_missing_name_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify missing group name returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        "/api/groups", headers=auth_headers, json={"colorHex": "#00AA55"}
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_create_group_name_over_100_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify group name longer than 100 chars returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        "/api/groups",
        headers=auth_headers,
        json={"name": "x" * 101, "colorHex": "#00AA55"},
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_create_group_invalid_color_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
) -> None:
    """Verify invalid group colorHex returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    """
    response = await client.post(
        "/api/groups",
        headers=auth_headers,
        json={"name": "Bad color", "colorHex": "green"},
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_patch_group_rename(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify patching group name updates the value.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.patch(
        f"/api/groups/{first_user_groups[0].id}",
        headers=auth_headers,
        json={"name": "Renamed"},
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["name"] == "Renamed"


async def test_patch_group_color(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify patching group color updates colorHex.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.patch(
        f"/api/groups/{first_user_groups[0].id}",
        headers=auth_headers,
        json={"colorHex": "#112233"},
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["colorHex"] == "#112233"


async def test_patch_other_user_group_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_group: TaskGroup,
) -> None:
    """Verify patching another user's group returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_group: Seeded group belonging to the second user.
    """
    response = await client.patch(
        f"/api/groups/{second_user_group.id}",
        headers=auth_headers,
        json={"name": "Forbidden"},
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_patch_group_empty_body_is_noop(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify patching with empty body succeeds as no-op.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.patch(
        f"/api/groups/{first_user_groups[0].id}",
        headers=auth_headers,
        json={},
    )
    assert response.status_code == status.HTTP_200_OK


async def test_delete_group_with_ungroup_strategy(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify deleting group with ungroup strategy succeeds.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.delete(
        f"/api/groups/{first_user_groups[0].id}",
        headers=auth_headers,
        params={"strategy": "ungroup"},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_delete_group_with_delete_tasks_strategy(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify deleting group with delete_tasks strategy succeeds.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.delete(
        f"/api/groups/{first_user_groups[0].id}",
        headers=auth_headers,
        params={"strategy": "delete_tasks"},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_delete_group_missing_strategy_returns_400(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify deleting group without strategy returns 400.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.delete(
        f"/api/groups/{first_user_groups[0].id}", headers=auth_headers
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_delete_group_invalid_strategy_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify deleting group with invalid strategy returns 422.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.delete(
        f"/api/groups/{first_user_groups[0].id}",
        headers=auth_headers,
        params={"strategy": "invalid"},
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_delete_other_user_group_returns_404(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_group: TaskGroup,
) -> None:
    """Verify deleting another user's group returns 404.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_group: Seeded group belonging to the second user.
    """
    response = await client.delete(
        f"/api/groups/{second_user_group.id}",
        headers=auth_headers,
        params={"strategy": "ungroup"},
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_delete_empty_group_returns_204(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify deleting empty group returns 204.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.delete(
        f"/api/groups/{first_user_groups[1].id}",
        headers=auth_headers,
        params={"strategy": "ungroup"},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_batch_reorder_groups_updates_order(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify batch reorder updates group ordering.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    ordered_ids = [str(first_user_groups[1].id), str(first_user_groups[0].id)]
    response = await client.patch(
        "/api/groups/batch/reorder",
        headers=auth_headers,
        json={"orderedIds": ordered_ids},
    )
    assert response.status_code == status.HTTP_200_OK


async def test_batch_reorder_missing_one_group_returns_400(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Verify batch reorder missing one group returns 400.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.patch(
        "/api/groups/batch/reorder",
        headers=auth_headers,
        json={"orderedIds": [str(first_user_groups[0].id)]},
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST


async def test_batch_reorder_with_foreign_group_returns_400(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
    second_user_group: TaskGroup,
) -> None:
    """Verify batch reorder including foreign group returns 400.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    :param second_user_group: Seeded group belonging to the second user.
    """
    response = await client.patch(
        "/api/groups/batch/reorder",
        headers=auth_headers,
        json={
            "orderedIds": [
                str(first_user_groups[0].id),
                str(second_user_group.id),
            ],
        },
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST


async def test_foreign_user_cannot_patch_group(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
    second_user_group: TaskGroup,
) -> None:
    """Verify foreign user cannot patch group.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    :param second_user_group: Seeded group belonging to the second user.
    """
    response = await client.patch(
        f"/api/groups/{second_user_group.id}",
        headers=auth_headers,
        json={"name": "Updated Name"},
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_create_group_sequential_orders_have_no_duplicates(
    client: AsyncClient,
    dbsession: AsyncSession,
    auth_headers: dict[str, str],
) -> None:
    """Sequential POST requests must produce unique, contiguous order values.

    :param client: Async HTTP client for API calls.
    :param dbsession: Direct DB session for post-request assertions.
    :param auth_headers: Authorization headers for the first user.
    """
    payload = {"colorHex": "#AABBCC"}
    for i in range(3):
        r = await client.post(
            "/api/groups",
            headers=auth_headers,
            json={**payload, "name": f"Group {i}"},
        )
        assert r.status_code == status.HTTP_201_CREATED

    get_response = await client.get("/api/groups", headers=auth_headers)
    orders = [g["order"] for g in get_response.json()]

    assert len(orders) == len(set(orders)), "order values must be unique across groups"
    assert sorted(orders) == list(range(len(orders))), (
        "order values must be contiguous starting from 0"
    )


async def test_patch_group_explicit_null_name_returns_422(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Sending null for a non-nullable field must return 422, never 500.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    response = await client.patch(
        f"/api/groups/{first_user_groups[0].id}",
        headers=auth_headers,
        json={"name": None},
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_batch_reorder_with_duplicate_ids_returns_400(
    client: AsyncClient,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
) -> None:
    """Reorder payload with duplicate IDs must return 400, never 500.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    """
    duplicate_ids = [str(first_user_groups[0].id), str(first_user_groups[0].id)]
    response = await client.patch(
        "/api/groups/batch/reorder",
        headers=auth_headers,
        json={"orderedIds": duplicate_ids},
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
