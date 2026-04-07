from fastapi import APIRouter, Depends, HTTPException, status

from e_planner_backend.db.dao.user import UserDAO, get_user_dao
from e_planner_backend.services.auth import create_access_token
from e_planner_backend.services.security import (
    DUMMY_HASH,
    hash_password,
    verify_password,
)
from e_planner_backend.web.api.auth.schema import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
)

router = APIRouter()


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterRequest,
    dao: UserDAO = Depends(get_user_dao),
) -> TokenResponse:
    """Register a new user."""

    if await dao.get_by_email(body.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email already registered"
        )

    hashed = hash_password(body.password)
    user = await dao.create(email=body.email, hashed_password=hashed, name=body.name)

    access_token = create_access_token(str(user.id))

    return TokenResponse(access_token=access_token)


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def login(
    body: LoginRequest,
    dao: UserDAO = Depends(get_user_dao),
) -> TokenResponse:
    """Authenticate a user and return JWT tokens."""

    user = await dao.get_by_email(body.email)
    password_valid = verify_password(
        body.password, user.hashed_password if user else DUMMY_HASH
    )
    if not user or not password_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    access_token = create_access_token(str(user.id))

    return TokenResponse(access_token=access_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout() -> None:
    """Logout a user on client side by clearing the access token."""
