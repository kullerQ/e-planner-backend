from __future__ import annotations

import uuid
from datetime import datetime
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic.alias_generators import to_camel

from e_planner_backend.enums import GroupDeleteStrategy
from e_planner_backend.web.api.schema import ColorHex


class TaskGroupResponse(BaseModel):
    """Response model for task group."""

    model_config = ConfigDict(
        from_attributes=True,
        alias_generator=to_camel,
        populate_by_name=True,
    )

    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    color_hex: ColorHex
    order: int
    created_at: datetime
    updated_at: datetime


class PostTaskGroupRequest(BaseModel):
    """Request model for creating task group."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    name: Annotated[str, Field(min_length=1, max_length=100)]
    color_hex: ColorHex


class PatchTaskGroupRequest(BaseModel):
    """Request model for updating task group."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    name: Annotated[str, Field(min_length=1, max_length=100)] | None = None
    color_hex: ColorHex | None = None

    @model_validator(mode="before")
    @classmethod
    def _reject_explicit_nulls(cls, data: Any) -> Any:
        if isinstance(data, dict):
            for k, v in data.items():
                if v is None:
                    raise ValueError(f"Field {k!r} cannot be set to null")
        return data


class TaskGroupReorderRequest(BaseModel):
    """Request model for bulk tasks group reorder."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    ordered_ids: list[uuid.UUID]

    @model_validator(mode="after")
    def _unique(self) -> TaskGroupReorderRequest:
        if len(set(self.ordered_ids)) != len(self.ordered_ids):
            raise ValueError("ordered_ids must be unique")
        return self


class TaskGroupBulkDeleteRequest(BaseModel):
    """Request model for bulk task group delete."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    group_ids: list[uuid.UUID]
    strategy: GroupDeleteStrategy = GroupDeleteStrategy.UNGROUP

    @model_validator(mode="after")
    def _unique(self) -> TaskGroupBulkDeleteRequest:
        if len(set(self.group_ids)) != len(self.group_ids):
            raise ValueError("group_ids must be unique")
        return self
