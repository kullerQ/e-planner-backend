from fastapi import FastAPI
from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.user import User


async def test_update_password(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """
    Tests user password update.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    url = fastapi_app.url_path_for("update_password")
    response = await client.patch(
        url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={"password": "newpassword"},
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == registered_user.name
    assert data["email"] == registered_user.email
    assert "preferences" in data
