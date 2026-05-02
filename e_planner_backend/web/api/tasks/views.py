import uuid
from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from e_planner_backend.db.dao.tag import TagDAO, get_tag_dao
from e_planner_backend.db.dao.task import TaskDAO, get_task_dao
from e_planner_backend.db.dao.task_group import TaskGroupDAO, get_task_group_dao
from e_planner_backend.db.models.task import Task
from e_planner_backend.db.models.user import User
from e_planner_backend.web.api.schema import RESPONSES_404
from e_planner_backend.web.api.tasks.schema import (
    BulkDeleteTasksRequest,
    BulkUpdateGroupRequest,
    BulkUpdatePriorityRequest,
    BulkUpdateTagsRequest,
    GetTasksParams,
    PatchTaskRequest,
    PostTaskRequest,
    TagResponse,
    TaskResponse,
)
from e_planner_backend.web.dependencies.auth import get_current_user

router = APIRouter()


async def _build_task_response(
    task: Task, current_user: User, tag_dao: TagDAO
) -> TaskResponse:
    """Build a TaskResponse for a single task, fetching its tags."""
    tags = await tag_dao.get_all_by_task_id(current_user.id, task.id)
    return TaskResponse.model_validate(task).model_copy(
        update={"tags": [TagResponse.model_validate(tag) for tag in tags]}
    )


async def _build_task_responses(
    tasks: Sequence[Task], current_user: User, tag_dao: TagDAO
) -> list[TaskResponse]:
    """Build TaskResponse list with tags loaded in a single batch query."""
    if not tasks:
        return []
    tags_by_task = await tag_dao.get_by_task_ids(
        current_user.id, [task.id for task in tasks]
    )
    return [
        TaskResponse.model_validate(task).model_copy(
            update={
                "tags": [
                    TagResponse.model_validate(tag)
                    for tag in tags_by_task.get(task.id, [])
                ]
            }
        )
        for task in tasks
    ]


@router.get("", status_code=status.HTTP_200_OK)
async def get_tasks(
    params: Annotated[GetTasksParams, Query()],
    current_user: User = Depends(get_current_user),
    task_dao: TaskDAO = Depends(get_task_dao),
    tag_dao: TagDAO = Depends(get_tag_dao),
) -> list[TaskResponse]:
    """Get all matching tasks for current user."""

    tasks: Sequence[Task] = await task_dao.get_all_filtered(
        current_user.id, **params.model_dump(exclude_unset=True)
    )

    return await _build_task_responses(tasks, current_user, tag_dao)


@router.get("/{task_id}", status_code=status.HTTP_200_OK, responses=RESPONSES_404)
async def get_task(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    task_dao: TaskDAO = Depends(get_task_dao),
    tag_dao: TagDAO = Depends(get_tag_dao),
) -> TaskResponse:
    """Get a specific task by ID."""

    task: Task | None = await task_dao.get_active_by_id(current_user.id, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )

    return await _build_task_response(task, current_user, tag_dao)


@router.post("", status_code=status.HTTP_201_CREATED)
async def post_tasks(
    body: PostTaskRequest,
    current_user: User = Depends(get_current_user),
    task_dao: TaskDAO = Depends(get_task_dao),
    group_dao: TaskGroupDAO = Depends(get_task_group_dao),
    tag_dao: TagDAO = Depends(get_tag_dao),
) -> TaskResponse:
    """Create a new task."""

    group_id = body.group_id
    if group_id is not None and not await group_dao.get_by_id(
        current_user.id, group_id
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found",
        )

    for tag_id in body.tag_ids:
        if not await tag_dao.get_by_id(current_user.id, tag_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Tag not found",
            )

    task: Task = await task_dao.create(current_user.id, **body.model_dump())
    return await _build_task_response(task, current_user, tag_dao)


@router.patch("/{task_id}", status_code=status.HTTP_200_OK, responses=RESPONSES_404)
async def update_task(
    task_id: uuid.UUID,
    body: PatchTaskRequest,
    current_user: User = Depends(get_current_user),
    task_dao: TaskDAO = Depends(get_task_dao),
    group_dao: TaskGroupDAO = Depends(get_task_group_dao),
    tag_dao: TagDAO = Depends(get_tag_dao),
) -> TaskResponse:
    """Update specified task."""

    task: Task | None = await task_dao.get_by_id_any(current_user.id, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )

    if (
        "group_id" in body.model_fields_set
        and body.group_id is not None
        and not await group_dao.get_by_id(current_user.id, body.group_id)
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Group not found",
        )

    if body.tag_ids is not None:
        for tag_id in body.tag_ids:
            if not await tag_dao.get_by_id(current_user.id, tag_id):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Tag not found",
                )

    task = await task_dao.update(task, **body.model_dump(exclude_unset=True))
    return await _build_task_response(task, current_user, tag_dao)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=RESPONSES_404,
)
async def soft_delete_task(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    dao: TaskDAO = Depends(get_task_dao),
) -> None:
    """Soft delete specified task."""

    task: Task | None = await dao.get_active_by_id(current_user.id, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )

    await dao.soft_delete(task)


@router.delete(
    "/{task_id}/permanent",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=RESPONSES_404,
)
async def hard_delete_task(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    dao: TaskDAO = Depends(get_task_dao),
) -> None:
    """Hard delete specified task."""

    task: Task | None = await dao.get_deleted_by_id(current_user.id, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )

    await dao.hard_delete(task)


@router.post(
    "/{task_id}/restore", status_code=status.HTTP_200_OK, responses=RESPONSES_404
)
async def restore_task(
    task_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    task_dao: TaskDAO = Depends(get_task_dao),
    tag_dao: TagDAO = Depends(get_tag_dao),
) -> TaskResponse:
    """Restore a soft-deleted task."""

    task: Task | None = await task_dao.get_deleted_by_id(current_user.id, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )

    task = await task_dao.restore(task)
    return await _build_task_response(task, current_user, tag_dao)


@router.patch("/bulk/group", status_code=status.HTTP_200_OK, responses=RESPONSES_404)
async def bulk_update_group(
    body: BulkUpdateGroupRequest,
    current_user: User = Depends(get_current_user),
    task_dao: TaskDAO = Depends(get_task_dao),
    group_dao: TaskGroupDAO = Depends(get_task_group_dao),
    tag_dao: TagDAO = Depends(get_tag_dao),
) -> list[TaskResponse]:
    """Bulk update group for multiple tasks."""

    valid_task_ids = await task_dao.filter_owner_active_ids(
        current_user.id, body.task_ids
    )

    group_id = body.group_id
    if group_id is not None and not await group_dao.get_by_id(
        current_user.id, group_id
    ):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Group not found"
        )

    updated_tasks = await task_dao.bulk_update(
        current_user.id, valid_task_ids, group_id=body.group_id
    )

    return await _build_task_responses(updated_tasks, current_user, tag_dao)


@router.patch("/bulk/priority", status_code=status.HTTP_200_OK)
async def bulk_update_priority(
    body: BulkUpdatePriorityRequest,
    current_user: User = Depends(get_current_user),
    task_dao: TaskDAO = Depends(get_task_dao),
    tag_dao: TagDAO = Depends(get_tag_dao),
) -> list[TaskResponse]:
    """Bulk update priority for multiple tasks."""

    valid_task_ids = await task_dao.filter_owner_active_ids(
        current_user.id, body.task_ids
    )

    updated_tasks = await task_dao.bulk_update(
        current_user.id, valid_task_ids, priority=body.priority
    )

    return await _build_task_responses(updated_tasks, current_user, tag_dao)


@router.post("/bulk/tags", status_code=status.HTTP_200_OK, responses=RESPONSES_404)
async def bulk_update_tags(
    body: BulkUpdateTagsRequest,
    current_user: User = Depends(get_current_user),
    task_dao: TaskDAO = Depends(get_task_dao),
    tag_dao: TagDAO = Depends(get_tag_dao),
) -> list[TaskResponse]:
    """Bulk add tags for multiple tasks."""

    valid_task_ids = await task_dao.filter_owner_active_ids(
        current_user.id, body.task_ids
    )

    for tag_id in body.tag_ids:
        if not await tag_dao.get_by_id(current_user.id, tag_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
            )

    updated_tasks = await task_dao.bulk_add_tags(
        current_user.id, valid_task_ids, tag_ids=body.tag_ids
    )

    return await _build_task_responses(updated_tasks, current_user, tag_dao)


@router.post("/bulk/delete", status_code=status.HTTP_204_NO_CONTENT)
async def bulk_delete_tasks(
    body: BulkDeleteTasksRequest,
    current_user: User = Depends(get_current_user),
    task_dao: TaskDAO = Depends(get_task_dao),
) -> None:
    """Bulk soft-delete owned tasks. Foreign / unknown ids are ignored."""
    if not body.task_ids:
        return
    await task_dao.bulk_soft_delete(current_user.id, body.task_ids)


@router.post("/bulk/empty-bin", status_code=status.HTTP_204_NO_CONTENT)
async def empty_bin(
    current_user: User = Depends(get_current_user),
    task_dao: TaskDAO = Depends(get_task_dao),
) -> None:
    """Permanently delete all soft-deleted tasks for the current user."""
    await task_dao.permanently_delete_soft_deleted(current_user.id)
