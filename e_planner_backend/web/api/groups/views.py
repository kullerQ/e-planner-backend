import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status

from e_planner_backend.db.dao.task_group import TaskGroupDAO, get_task_group_dao
from e_planner_backend.db.models.user import User
from e_planner_backend.enums import GroupDeleteStrategy
from e_planner_backend.web.api.groups.schema import (
    PatchTaskGroupRequest,
    PostTaskGroupRequest,
    TaskGroupBulkDeleteRequest,
    TaskGroupReorderRequest,
    TaskGroupResponse,
)
from e_planner_backend.web.api.schema import RESPONSES_400, RESPONSES_404
from e_planner_backend.web.dependencies.auth import get_current_user

router = APIRouter()


@router.get("", status_code=status.HTTP_200_OK)
async def get_groups(
    current_user: User = Depends(get_current_user),
    dao: TaskGroupDAO = Depends(get_task_group_dao),
) -> list[TaskGroupResponse]:
    """Get all task groups for current user."""

    groups = await dao.get_all_by_user_id(current_user.id)

    result: list[TaskGroupResponse] = [
        TaskGroupResponse.model_validate(group) for group in groups
    ]

    return result


@router.post("", status_code=status.HTTP_201_CREATED)
async def post_group(
    body: PostTaskGroupRequest,
    current_user: User = Depends(get_current_user),
    dao: TaskGroupDAO = Depends(get_task_group_dao),
) -> TaskGroupResponse:
    """Create a new task group."""

    group = await dao.create(current_user.id, **body.model_dump())

    return TaskGroupResponse.model_validate(group)


@router.patch("/{group_id}", status_code=status.HTTP_200_OK, responses=RESPONSES_404)
async def update_group(
    group_id: uuid.UUID,
    body: PatchTaskGroupRequest,
    current_user: User = Depends(get_current_user),
    dao: TaskGroupDAO = Depends(get_task_group_dao),
) -> TaskGroupResponse:
    """Update specified task group."""

    group = await dao.get_by_id(current_user.id, group_id)
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task group not found"
        )

    group = await dao.update(group, **body.model_dump(exclude_unset=True))

    return TaskGroupResponse.model_validate(group)


@router.delete(
    "/{group_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=RESPONSES_404,
)
async def delete_group(
    group_id: uuid.UUID,
    strategy: Annotated[GroupDeleteStrategy, Query(description="Delete strategy")],
    current_user: User = Depends(get_current_user),
    dao: TaskGroupDAO = Depends(get_task_group_dao),
) -> None:
    """Delete specified task group."""

    group = await dao.get_by_id(current_user.id, group_id)
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task group not found"
        )

    is_cascade = strategy == GroupDeleteStrategy.DELETE_TASKS

    await dao.delete(group, cascade=is_cascade)


@router.patch(
    "/batch/reorder",
    status_code=status.HTTP_200_OK,
    responses=RESPONSES_400,
)
async def batch_reorder_groups(
    body: TaskGroupReorderRequest,
    current_user: User = Depends(get_current_user),
    dao: TaskGroupDAO = Depends(get_task_group_dao),
) -> list[TaskGroupResponse]:
    """
    Atomically reorder all groups.

    Every group owned by the user must be represented.
    """

    try:
        reordered = await dao.reorder_groups(current_user.id, body.ordered_ids)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e

    return [TaskGroupResponse.model_validate(g) for g in reordered]


@router.post(
    "/batch/delete",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=RESPONSES_400,
)
async def batch_delete_groups(
    body: TaskGroupBulkDeleteRequest,
    current_user: User = Depends(get_current_user),
    dao: TaskGroupDAO = Depends(get_task_group_dao),
) -> None:
    """Bulk delete multiple task groups."""

    is_cascade = body.strategy == GroupDeleteStrategy.DELETE_TASKS

    await dao.bulk_delete(current_user.id, body.group_ids, cascade=is_cascade)
