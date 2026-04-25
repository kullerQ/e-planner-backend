from fastapi import Depends
from fastapi.routing import APIRouter

from e_planner_backend.web.api import (
    activity,
    auth,
    docs,
    echo,
    groups,
    jobs,
    monitoring,
    tags,
    tasks,
    users,
)
from e_planner_backend.web.dependencies.auth import get_current_user

api_router = APIRouter()
api_router.include_router(monitoring.router)
api_router.include_router(docs.router)
api_router.include_router(echo.router, prefix="/echo", tags=["echo"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(
    users.router,
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(get_current_user)],
)
api_router.include_router(
    groups.router,
    prefix="/groups",
    tags=["groups"],
    dependencies=[Depends(get_current_user)],
)
api_router.include_router(
    tags.router,
    prefix="/tags",
    tags=["tags"],
    dependencies=[Depends(get_current_user)],
)
api_router.include_router(
    tasks.router,
    prefix="/tasks",
    tags=["tasks"],
    dependencies=[Depends(get_current_user)],
)
api_router.include_router(
    activity.router,
    prefix="/activity",
    tags=["activity"],
    dependencies=[Depends(get_current_user)],
)
api_router.include_router(
    jobs.router,
    prefix="/jobs",
    tags=["jobs"],
    dependencies=[Depends(get_current_user)],
)
