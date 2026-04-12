from fastapi import APIRouter, Depends, HTTPException, UploadFile, status

from e_planner_backend.db.dao.user import UserDAO, get_user_dao
from e_planner_backend.db.models.user import User
from e_planner_backend.services.security import hash_password, verify_password
from e_planner_backend.web.api.schema import MessageResponse
from e_planner_backend.web.api.users.schema import (
    UpdateEmailRequest,
    UpdateNameRequest,
    UpdatePasswordRequest,
    UpdatePreferencesRequest,
    UploadAvatarResponse,
    UserProfileResponse,
)
from e_planner_backend.web.dependencies.auth import get_current_user
from e_planner_backend.web.dependencies.files import valid_image

router = APIRouter()


@router.get("/me")
async def get_profile(
    current_user: User = Depends(get_current_user),
) -> UserProfileResponse:
    """Get current user profile."""

    return UserProfileResponse.model_validate(current_user)


@router.patch("/me")
async def update_profile(
    body: UpdateNameRequest,
    current_user: User = Depends(get_current_user),
    dao: UserDAO = Depends(get_user_dao),
) -> UserProfileResponse:
    """Update current user name."""

    user = await dao.update(current_user, name=body.name)

    return UserProfileResponse.model_validate(user)


@router.patch("/me/email")
async def update_email(
    body: UpdateEmailRequest,
    current_user: User = Depends(get_current_user),
    dao: UserDAO = Depends(get_user_dao),
) -> UserProfileResponse:
    """Update current user email."""

    if current_user.email == body.email:
        return UserProfileResponse.model_validate(current_user)

    if await dao.get_by_email(body.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email already in use"
        )

    user = await dao.update(current_user, email=body.email)

    return UserProfileResponse.model_validate(user)


@router.patch("/me/password")
async def update_password(
    body: UpdatePasswordRequest,
    current_user: User = Depends(get_current_user),
    dao: UserDAO = Depends(get_user_dao),
) -> MessageResponse:
    """Update current user password."""

    if not verify_password(body.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Current password is incorrect",
        )

    await dao.update(current_user, hashed_password=hash_password(body.new_password))

    return MessageResponse(detail="Password updated.")


@router.patch("/me/preferences")
async def update_preferences(
    body: UpdatePreferencesRequest,
    current_user: User = Depends(get_current_user),
    dao: UserDAO = Depends(get_user_dao),
) -> UserProfileResponse:
    """Update current user preferences."""

    merged = {
        **current_user.preferences,
        **body.model_dump(exclude_none=True, by_alias=True),
    }
    user = await dao.update(current_user, preferences=merged)

    return UserProfileResponse.model_validate(user)


@router.post("/me/avatar")
async def upload_avatar(
    file: UploadFile = Depends(valid_image),
    current_user: User = Depends(get_current_user),
    dao: UserDAO = Depends(get_user_dao),
) -> UploadAvatarResponse:
    """Upload current user avatar."""

    # TODO: Implement avatar upload logic
    # For now, just return mock-up url

    return UploadAvatarResponse(avatar_url="https://example.com/avatar.jpg")
