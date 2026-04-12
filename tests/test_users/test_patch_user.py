from fastapi import FastAPI
from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.user import User


async def test_update_name(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user name update.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={"name": "New Name"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "New Name"
    assert data["email"] == registered_user.email
    assert "preferences" in data


async def test_update_to_empty_name(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user name update to empty string.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url, headers={"Authorization": f"Bearer {user_token}"}, json={"name": ""}
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_max_length_name(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user name update to maximum length.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url, headers={"Authorization": f"Bearer {user_token}"}, json={"name": "a" * 255}
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "a" * 255
    assert data["email"] == registered_user.email
    assert "preferences" in data


async def test_too_long_name(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user name update to too long string.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url, headers={"Authorization": f"Bearer {user_token}"}, json={"name": "a" * 256}
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
