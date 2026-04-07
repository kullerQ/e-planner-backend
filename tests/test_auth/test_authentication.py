from fastapi import FastAPI
from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.user import User


async def test_correct_credentials(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
) -> None:
    """
    Tests user authentication with correct credentials.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    """
    url = fastapi_app.url_path_for("login")
    response = await client.post(
        url,
        json={
            "email": registered_user.email,
            "password": "test_password",
        },
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access_token" in response.json()


async def test_wrong_password(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
) -> None:
    """
    Tests user authentication with wrong password.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    """
    url = fastapi_app.url_path_for("login")
    response = await client.post(
        url,
        json={
            "email": registered_user.email,
            "password": "wrong_password",
        },
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


async def test_non_existent_email(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests user authentication with non-existent email.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    # Authenticate with non-existent email
    login_url = fastapi_app.url_path_for("login")
    response = await client.post(
        login_url,
        json={"email": "nonexistent@example.com", "password": "test_password"},
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


async def test_missing_email(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests user authentication with missing email.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    # Authenticate with missing email
    login_url = fastapi_app.url_path_for("login")
    response = await client.post(login_url, json={"password": "test_password"})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_missing_password(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests user authentication with missing password.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    # Authenticate with missing password
    login_url = fastapi_app.url_path_for("login")
    response = await client.post(login_url, json={"email": "test@example.com"})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_empty_body(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests user authentication with empty body.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    # Authenticate with empty body
    login_url = fastapi_app.url_path_for("login")
    response = await client.post(login_url, json={})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_timing_attack_resistance(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
) -> None:
    """
    Tests that authentication is resistant to timing attacks.

    This test verifies that the authentication endpoint takes approximately
    the same amount of time regardless of whether the email or password is incorrect.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    """
    import time

    url = fastapi_app.url_path_for("login")

    start_time = time.time()
    await client.post(
        url,
        json={
            "email": registered_user.email,
            "password": "wrong_password",
        },
    )
    correct_email_time = time.time() - start_time

    start_time = time.time()
    await client.post(
        url,
        json={
            "email": "wrong@example.com",
            "password": "test_password",
        },
    )
    wrong_email_time = time.time() - start_time

    assert abs(correct_email_time - wrong_email_time) < 0.05
