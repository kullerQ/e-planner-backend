import jwt
from fastapi import FastAPI
from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.user import User


async def test_correct_registration(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests correct user registration endpoint.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    name: str = "test_user"
    email: str = "test@example.com"
    password: str = "test_password"  # noqa: S105

    url = fastapi_app.url_path_for("register")
    response = await client.post(
        url, json={"name": name, "email": email, "password": password}
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert "access_token" in response.json()


async def test_valid_jwt(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests valid JWT token generation and validation.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    name: str = "test_user"
    email: str = "test@example.com"
    password: str = "test_password"  # noqa: S105

    # Register a user
    register_url = fastapi_app.url_path_for("register")
    response = await client.post(
        register_url, json={"name": name, "email": email, "password": password}
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert "access_token" in response.json()

    # Extract token
    token = response.json()["access_token"]

    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0

    decoded = jwt.decode(token, options={"verify_signature": False})
    assert "sub" in decoded
    assert "exp" in decoded


async def test_dublicate_email(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
) -> None:
    """
    Tests user registration with duplicate email.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    """
    url = fastapi_app.url_path_for("register")
    response = await client.post(
        url,
        json={
            "name": registered_user.name,
            "email": registered_user.email,
            "password": "test_password",
        },
    )

    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.json()["detail"] == "Email already registered"


async def test_empty_body(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests user registration with empty body.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    # Register a user
    register_url = fastapi_app.url_path_for("register")
    response = await client.post(register_url, json={})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_missing_email(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests user registration with missing email.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    name: str = "test_user"
    password: str = "test_password"  # noqa: S105

    # Register a user
    register_url = fastapi_app.url_path_for("register")
    response = await client.post(
        register_url, json={"name": name, "password": password}
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_missing_password(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests user registration with missing password.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    name: str = "test_user"
    email: str = "test@example.com"

    # Register a user
    register_url = fastapi_app.url_path_for("register")
    response = await client.post(register_url, json={"name": name, "email": email})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_invalid_email(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests user registration with invalid email.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    name: str = "test_user"
    email: str = "invalid_email"
    password: str = "test_password"  # noqa: S105

    # Register a user
    register_url = fastapi_app.url_path_for("register")
    response = await client.post(
        register_url, json={"name": name, "email": email, "password": password}
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_too_short_password(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests user registration with too short password.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    name: str = "test_user"
    email: str = "test@example.com"
    password: str = "123"  # noqa: S105

    # Register a user
    register_url = fastapi_app.url_path_for("register")
    response = await client.post(
        register_url, json={"name": name, "email": email, "password": password}
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_too_long_password(client: AsyncClient, fastapi_app: FastAPI) -> None:
    """
    Tests user registration with too long password.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    name: str = "test_user"
    email: str = "test@example.com"
    password: str = "a" * 129

    # Register a user
    register_url = fastapi_app.url_path_for("register")
    response = await client.post(
        register_url, json={"name": name, "email": email, "password": password}
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


async def test_email_case_insensitive(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
) -> None:
    """
    Tests user registration with email case insensitive.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    """
    url = fastapi_app.url_path_for("register")
    response = await client.post(
        url,
        json={
            "name": registered_user.name,
            "email": registered_user.email.upper(),
            "password": "test_password",
        },
    )

    assert response.status_code == status.HTTP_409_CONFLICT
