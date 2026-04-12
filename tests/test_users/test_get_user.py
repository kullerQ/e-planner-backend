from fastapi import FastAPI
from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.user import User


async def test_user_retrieves_profile(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user profile retrieval.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("get_profile")
    response = await client.get(url, headers={"Authorization": f"Bearer {user_token}"})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == registered_user.name
    assert data["email"] == registered_user.email
    assert "preferences" in data


async def test_unauthenticated_user_cannot_retrieve_profile(
    client: AsyncClient,
    fastapi_app: FastAPI,
) -> None:
    """
    Tests that profile retrieval without a token returns 401.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    url = fastapi_app.url_path_for("get_profile")
    response = await client.get(url)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


async def test_default_preferences_structure(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests that new users have a default preferences structure.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("get_profile")
    response = await client.get(url, headers={"Authorization": f"Bearer {user_token}"})

    default_preferences = {
        "defaultPriority": "medium",
        "defaultStatus": "todo",
        "weekStartsOn": "monday",
        "dashboardLayout": [],
    }

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "preferences" in data
    assert data["preferences"] == default_preferences
