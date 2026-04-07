from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def test_db_connection(dbsession: AsyncSession) -> None:
    """Verify database connectivity by executing SELECT 1."""
    result = await dbsession.execute(text("SELECT 1"))
    assert result.scalar() == 1
