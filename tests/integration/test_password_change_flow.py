from fastapi import FastAPI
from httpx import AsyncClient
from starlette import status

from e_planner_backend.db.models.user import User


async def test_login_with_updated_password(
    client: AsyncClient,
    fastapi_app: FastAPI,
    registered_user: User,
    user_token: str,
) -> None:
    """Verify login works with new password and old password is rejected after update.

    :param client: client for the app.
    :param fastapi_app: current FastAPI application.
    :param registered_user: pre-created user inserted directly into DB.
    :param user_token: valid JWT for the registered user.
    """
    # Update password
    patch_url = fastapi_app.url_path_for("update_password")
    patch_response = await client.patch(
        patch_url,
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "currentPassword": "test_password",
            "newPassword": "newpassword",
        },
    )
    assert patch_response.status_code == status.HTTP_200_OK

    login_url = fastapi_app.url_path_for("login")

    # New password working
    response = await client.post(
        login_url,
        json={
            "email": registered_user.email,
            "password": "newpassword",
        },
    )
    assert response.status_code == status.HTTP_200_OK
    assert "access_token" in response.json()

    # Old password being rejected
    response = await client.post(
        login_url,
        json={
            "email": registered_user.email,
            "password": "test_password",
        },
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
