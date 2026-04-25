from fastapi import APIRouter, Depends, status

from e_planner_backend.db.dao.activity import ActivityDAO, get_activity_dao
from e_planner_backend.db.models.user import User
from e_planner_backend.web.api.activity.schema import ActivityDayResponse
from e_planner_backend.web.dependencies.auth import get_current_user

router = APIRouter()


@router.get("", status_code=status.HTTP_200_OK)
async def get_activity(
    current_user: User = Depends(get_current_user),
    dao: ActivityDAO = Depends(get_activity_dao),
) -> list[ActivityDayResponse]:
    """Get the trailing-365-day task completion heatmap for the current user."""
    rows = await dao.get_completion_heatmap(current_user.id)
    return [ActivityDayResponse(date=day, count=count) for day, count in rows]
