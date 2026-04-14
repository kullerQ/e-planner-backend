from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from e_planner_backend.db.dao.user import UserDAO, get_user_dao
from e_planner_backend.db.models.user import User
from e_planner_backend.exceptions import ExpiredTokenError, InvalidTokenError
from e_planner_backend.services.auth import decode_access_token

bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    dao: UserDAO = Depends(get_user_dao),
) -> User:
    """Validate JWT and return the authenticated user."""

    try:
        payload = decode_access_token(credentials.credentials)
    except (ExpiredTokenError, InvalidTokenError) as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        ) from e

    user = await dao.get_by_id(payload["sub"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user
