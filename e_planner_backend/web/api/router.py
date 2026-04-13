from fastapi import Depends
from fastapi.routing import APIRouter

from e_planner_backend.web.api import (
    auth,
    docs,
    echo,
    monitoring,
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
