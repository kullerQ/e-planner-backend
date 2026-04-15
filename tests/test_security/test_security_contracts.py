from collections.abc import Callable

from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.tag import Tag
from e_planner_backend.db.models.task import Task
from e_planner_backend.db.models.task_group import TaskGroup
from e_planner_backend.db.models.user import User

PROTECTED_ROUTES = [
    ("GET", "/api/users/me"),
    ("GET", "/api/tasks"),
    ("GET", "/api/groups"),
    ("GET", "/api/tags"),
    ("GET", "/api/activity"),
]


async def test_all_protected_routes_without_token_return_401(
    client: AsyncClient,
) -> None:
    """Verify all protected routes reject missing tokens.

    :param client: Async HTTP client for API calls.
    """
    for method, route in PROTECTED_ROUTES:
        response = await client.request(method, route)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


async def test_all_protected_routes_with_expired_jwt_return_401(
    client: AsyncClient,
    registered_user: User,
    expired_token_for_subject: Callable[[str], str],
) -> None:
    """Verify all protected routes reject expired JWTs.

    :param client: Async HTTP client for API calls.
    :param registered_user: Seeded first user instance.
    :param expired_token_for_subject: Fixture that builds expired access tokens.
    """
    token = expired_token_for_subject(str(registered_user.id))
    for method, route in PROTECTED_ROUTES:
        response = await client.request(
            method, route, headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


async def test_all_protected_routes_with_malformed_jwt_return_401(
    client: AsyncClient,
) -> None:
    """Verify all protected routes reject malformed JWTs.

    :param client: Async HTTP client for API calls.
    """
    malformed = "not.a.real.jwt"
    for method, route in PROTECTED_ROUTES:
        response = await client.request(
            method,
            route,
            headers={"Authorization": f"Bearer {malformed}"},
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


async def test_access_other_user_resource_returns_404_not_403(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_tasks: list[Task],
) -> None:
    """Verify cross-user task access returns 404 (not 403).

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_tasks: Seeded tasks belonging to the second user.
    """
    response = await client.get(
        f"/api/tasks/{second_user_tasks[0].id}", headers=auth_headers
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_group_filter_with_other_user_group_returns_empty_array(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_group: TaskGroup,
) -> None:
    """Verify filtering by foreign group id returns an empty array.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_group: Seeded task group belonging to the second user.
    """
    response = await client.get(
        "/api/tasks",
        headers=auth_headers,
        params={"groupId": str(second_user_group.id)},
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


async def test_filters_with_foreign_valid_uuids_leak_no_data(
    client: AsyncClient,
    auth_headers: dict[str, str],
    second_user_group: TaskGroup,
    second_user_tag: Tag,
) -> None:
    """Verify foreign UUID filters do not leak task data.

    :param client: Async HTTP client for API calls.
    :param auth_headers: Authorization headers for the first user.
    :param second_user_group: Seeded task group belonging to the second user.
    :param second_user_tag: Seeded tag belonging to the second user.
    """
    response = await client.get(
        "/api/tasks",
        headers=auth_headers,
        params={
            "groupId": str(second_user_group.id),
            "tagId": str(second_user_tag.id),
        },
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []
