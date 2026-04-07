from __future__ import annotations

from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class TokenResponse(BaseModel):
    """Response model for login."""

    model_config = ConfigDict(from_attributes=True)

    access_token: str
    token_type: str = "bearer"  # noqa: S105


class _EmailRequest(BaseModel):
    """Base model that normalizes the email field to lowercase."""

    email: EmailStr

    @field_validator("email", mode="after")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        """Normalize email to lowercase."""
        return v.lower()


class LoginRequest(_EmailRequest):
    """Payload for user login."""

    password: str


class RegisterRequest(_EmailRequest):
    """Payload for user registration."""

    password: Annotated[str, Field(min_length=8, max_length=128)]
    name: str
