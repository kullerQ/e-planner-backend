from fastapi import FastAPI
from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.user import User


async def test_update_single_preference(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user preference update.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    default_preferences = registered_user.preferences
    default_preferences["defaultPriority"] = "high"

    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={"preferences": {"defaultPriority": "high"}},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["preferences"] == default_preferences
    assert data["preferences"] != registered_user.preferences


async def test_update_dashboard_layout(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user dashboard layout update.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    first_dashboard_layout = []
    layout_item = {"widgetId": "clock", "col": 1, "row": 1, "colSpan": 3, "rowSpan": 2}
    first_dashboard_layout.append(layout_item)

    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={"preferences": {"dashboardLayout": first_dashboard_layout}},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["preferences"] == first_dashboard_layout
    assert data["preferences"] != registered_user.preferences

    second_dashboard_layout = []
    layout_item = {
        "widgetId": "weather",
        "col": 4,
        "row": 1,
        "colSpan": 2,
        "rowSpan": 2,
    }
    second_dashboard_layout.append(layout_item)

    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={"preferences": {"dashboardLayout": second_dashboard_layout}},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["preferences"] == second_dashboard_layout
    assert data["preferences"] != first_dashboard_layout
    assert data["preferences"] != registered_user.preferences


async def test_update_preferences_with_empty_body(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user preference update with empty body.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["preferences"] == registered_user.preferences


async def test_update_preferences_with_invalid_priority(
    client: AsyncClient,
    fastapi_app: FastAPI,
    user_token: str,
) -> None:
    """
    Tests user preference update with invalid week start value.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={"preferences": {"defaultPriority": "invalid"}},
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_update_preferences_with_invalid_week_start(
    client: AsyncClient,
    fastapi_app: FastAPI,
    user_token: str,
) -> None:
    """
    Tests user preference update with invalid week start value.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={"preferences": {"weekStartsOn": "invalid"}},
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
