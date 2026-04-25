"""Background jobs that run outside the per-request transaction."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from e_planner_backend.db.dao.task import TaskDAO


async def purge_deleted_tasks(
    session_factory: async_sessionmaker[AsyncSession],
) -> int:
    """Hard-delete soft-deleted tasks whose retention window has expired."""
    async with session_factory() as session, session.begin():
        return await TaskDAO(session).hard_delete_due_for_purge()
