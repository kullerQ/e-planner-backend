from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import jwt
from fastapi import HTTPException, status

from e_planner_backend.settings import settings


def create_access_token(subject: str) -> str:
    """Create a short-lived JWT access token."""

    expire = datetime.now(UTC) + settings.auth.JWT_EXPIRATION
    payload = {"sub": subject, "exp": expire, "type": "access"}
    return jwt.encode(
        payload,
        settings.auth.JWT_SECRET_KEY,
        algorithm=settings.auth.JWT_ALGORITHM,
    )


def decode_access_token(token: str) -> dict[str, Any]:
    """Decode and verify an access token. Raises HTTP 401 on failure."""

    try:
        payload = jwt.decode(
            token,
            settings.auth.JWT_SECRET_KEY,
            algorithms=[settings.auth.JWT_ALGORITHM],
        )
        if payload.get("type") != "access":
            raise ValueError("Wrong token type")
        return payload
    except jwt.ExpiredSignatureError as err:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        ) from err
    except (jwt.InvalidTokenError, ValueError) as err:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from err
