from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from e_planner_backend.db.dependencies import get_db_session_factory
from e_planner_backend.services.jobs import purge_deleted_tasks

router = APIRouter()


@router.post(
    "/purge-deleted-tasks",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def trigger_purge_deleted_tasks(
    session_factory: async_sessionmaker[AsyncSession] = Depends(
        get_db_session_factory,
    ),
) -> None:
    """Trigger the hard-delete-purge job for soft-deleted tasks past retention."""
    await purge_deleted_tasks(session_factory)
