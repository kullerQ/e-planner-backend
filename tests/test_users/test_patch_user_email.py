from fastapi import FastAPI
from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.user import User


async def test_update_email(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user email update.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={"email": "newemail@example.com"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == registered_user.name
    assert data["email"] == "newemail@example.com"
    assert "preferences" in data


async def test_update_to_empty_email(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user email update to empty string.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url, headers={"Authorization": f"Bearer {user_token}"}, json={"email": ""}
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_update_to_invalid_email(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user email update to invalid format.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={"email": "invalidemail"},
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_update_to_current_email(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user email update to current email.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={"email": registered_user.email},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == registered_user.name
    assert data["email"] == registered_user.email
    assert "preferences" in data


async def test_update_to_taken_email(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
    second_registered_user: User,
) -> None:
    """
    Tests user email update to an email already taken by another user.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    :param second_registered_user: second pre-created user whose email is already taken.
    """
    url = fastapi_app.url_path_for("update_profile")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={"email": second_registered_user.email},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
