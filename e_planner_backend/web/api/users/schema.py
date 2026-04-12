from __future__ import annotations

import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from pydantic.alias_generators import to_camel


class _DashboardWidget(BaseModel):
    """Dashboard widget configuration."""

    model_config = ConfigDict(
        from_attributes=True,
        alias_generator=to_camel,
        populate_by_name=True,
    )

    widget_id: str
    col: int
    row: int
    col_span: int
    row_span: int


class _UserPreferences(BaseModel):
    """User preferences."""

    model_config = ConfigDict(
        from_attributes=True,
        alias_generator=to_camel,
        populate_by_name=True,
    )

    default_priority: Literal["critical", "high", "medium", "low"] | None
    default_status: Literal["todo", "in_progress", "delayed", "completed", "cancelled"]
    week_starts_on: Literal["monday", "sunday"]
    dashboard_layout: list[_DashboardWidget]


class UserProfileResponse(BaseModel):
    """Response model for user profile."""

    model_config = ConfigDict(
        from_attributes=True,
        alias_generator=to_camel,
        populate_by_name=True,
    )

    id: uuid.UUID
    name: str
    email: EmailStr
    avatar_url: str | None = None
    preferences: _UserPreferences
    created_at: datetime
    updated_at: datetime


class UpdateNameRequest(BaseModel):
    """Request model for updating user name."""

    name: Annotated[str, Field(min_length=1, max_length=255)]


class UpdateEmailRequest(BaseModel):
    """Request model for updating user email."""

    email: Annotated[EmailStr, Field(min_length=1, max_length=254)]


class UpdatePasswordRequest(BaseModel):
    """Request model for updating user password."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    current_password: Annotated[str, Field(min_length=8, max_length=128)]
    new_password: Annotated[str, Field(min_length=8, max_length=128)]


class UpdatePreferencesRequest(BaseModel):
    """Request model for updating user preferences (shallow merge)."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    default_priority: Literal["critical", "high", "medium", "low"] | None = None
    default_status: (
        Literal["todo", "in_progress", "delayed", "completed", "cancelled"] | None
    ) = None
    week_starts_on: Literal["monday", "sunday"] | None = None
    dashboard_layout: list[_DashboardWidget] | None = None


class UploadAvatarResponse(BaseModel):
    """Response model for uploading user avatar."""

    model_config = ConfigDict(
        from_attributes=True,
        alias_generator=to_camel,
        populate_by_name=True,
    )

    avatar_url: str
