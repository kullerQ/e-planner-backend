from fastapi import FastAPI
from httpx import AsyncClient
from starlette import status


async def test_logout(
    client: AsyncClient,
    fastapi_app: FastAPI,
    user_token: str,
) -> None:
    """
    Tests user logout.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param user_token: valid JWT for a pre-created user.
    """
    url = fastapi_app.url_path_for("logout")
    response = await client.post(url, headers={"Authorization": f"Bearer {user_token}"})

    assert response.status_code == status.HTTP_204_NO_CONTENT


async def test_unauthenticated_logout(
    client: AsyncClient,
    fastapi_app: FastAPI,
) -> None:
    """
    Tests that logout without a token returns 401.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    """
    url = fastapi_app.url_path_for("logout")
    response = await client.post(url)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
