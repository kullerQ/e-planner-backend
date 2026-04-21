import uuid

from fastapi import APIRouter, Depends, HTTPException, status

from e_planner_backend.db.dao.tag import TagDAO, get_tag_dao
from e_planner_backend.db.models.user import User
from e_planner_backend.web.api.schema import RESPONSES_404, RESPONSES_409
from e_planner_backend.web.api.tags.schema import TaskTagRequest, TaskTagResponse
from e_planner_backend.web.dependencies.auth import get_current_user

router = APIRouter()


@router.get("", status_code=status.HTTP_200_OK)
async def get_tags(
    current_user: User = Depends(get_current_user),
    dao: TagDAO = Depends(get_tag_dao),
) -> list[TaskTagResponse]:
    """Get all task tags for current user."""

    tags = await dao.get_all_by_user_id(current_user.id)

    result: list[TaskTagResponse] = [
        TaskTagResponse.model_validate(tag) for tag in tags
    ]

    return result


@router.post("", status_code=status.HTTP_201_CREATED, responses=RESPONSES_409)
async def post_tag(
    body: TaskTagRequest,
    current_user: User = Depends(get_current_user),
    dao: TagDAO = Depends(get_tag_dao),
) -> TaskTagResponse:
    """Create a new task tag."""

    try:
        tag = await dao.create(current_user.id, **body.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    return TaskTagResponse.model_validate(tag)


@router.patch(
    "/{tag_id}",
    status_code=status.HTTP_200_OK,
    responses={**RESPONSES_404, **RESPONSES_409},
)
async def update_task_group(
    tag_id: uuid.UUID,
    body: TaskTagRequest,
    current_user: User = Depends(get_current_user),
    dao: TagDAO = Depends(get_tag_dao),
) -> TaskTagResponse:
    """Update specified task tag."""

    tag = await dao.get_by_id(current_user.id, tag_id)
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
        )

    try:
        tag = await dao.update(tag, **body.model_dump(exclude_unset=True))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e)) from e

    return TaskTagResponse.model_validate(tag)


@router.delete(
    "/{tag_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=RESPONSES_404,
)
async def delete_task_group(
    tag_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    dao: TagDAO = Depends(get_tag_dao),
) -> None:
    """Delete specified task group."""

    tag = await dao.get_by_id(current_user.id, tag_id)
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
        )

    await dao.delete(tag)
