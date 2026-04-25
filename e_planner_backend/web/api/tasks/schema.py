from __future__ import annotations

import uuid
from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

from e_planner_backend.enums import TaskPriority, TaskStatus
from e_planner_backend.web.api.schema import ColorHex, NullableUUID


class TagResponse(BaseModel):
    """Response model for tag."""

    model_config = ConfigDict(
        from_attributes=True,
        alias_generator=to_camel,
        populate_by_name=True,
    )

    id: uuid.UUID
    name: str


class TaskResponse(BaseModel):
    """Response model for task."""

    model_config = ConfigDict(
        from_attributes=True,
        alias_generator=to_camel,
        populate_by_name=True,
    )

    id: uuid.UUID
    user_id: uuid.UUID
    group_id: uuid.UUID | None
    title: str
    notes: str | None
    priority: TaskPriority
    status: TaskStatus
    color_hex: ColorHex | None
    color_inherited: bool
    is_deleted: bool
    tags: list[TagResponse] = []
    due_date: datetime | None
    completed_at: datetime | None
    deleted_at: datetime | None
    deleted_auto_at: datetime | None
    created_at: datetime
    updated_at: datetime


class GetTasksParams(BaseModel):
    """Query parameters for getting tasks."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    is_deleted: Annotated[bool, Field(alias="deleted", default=False)] = False
    group_id: NullableUUID = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    due_before: datetime | None = None
    due_after: datetime | None = None


class PostTaskRequest(BaseModel):
    """Request model for creating task."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    title: Annotated[str, Field(min_length=1, max_length=500)]
    group_id: uuid.UUID | None = None
    notes: str | None = None
    priority: TaskPriority | None = TaskPriority.MEDIUM
    status: TaskStatus | None = TaskStatus.TODO
    color_hex: ColorHex | None = None
    color_inherited: bool = False
    due_date: datetime | None = None
    tag_ids: list[uuid.UUID] = []


class PatchTaskRequest(BaseModel):
    """Request model for updating task."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    title: Annotated[str, Field(min_length=1, max_length=500)] | None = None
    group_id: uuid.UUID | None = None
    notes: str | None = None
    priority: TaskPriority | None = None
    status: TaskStatus | None = None
    color_hex: ColorHex | None = None
    color_inherited: bool | None = None
    due_date: datetime | None = None
    tag_ids: list[uuid.UUID] | None = None
    is_deleted: bool | None = None


class BulkUpdateGroupRequest(BaseModel):
    """Request model for bulk tasks group update."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    task_ids: list[uuid.UUID]
    group_id: uuid.UUID | None


class BulkUpdatePriorityRequest(BaseModel):
    """Request model for bulk tasks priority update."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    task_ids: list[uuid.UUID]
    priority: TaskPriority


class BulkUpdateStatusRequest(BaseModel):
    """Request model for bulk tasks status update."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    task_ids: list[uuid.UUID]
    status: TaskStatus


class BulkUpdateTagsRequest(BaseModel):
    """Request model for bulk tasks tags update."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    task_ids: list[uuid.UUID]
    tag_ids: list[uuid.UUID]


class BulkDeleteTasksRequest(BaseModel):
    """Request model for bulk tasks deletion."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )

    task_ids: list[uuid.UUID]
