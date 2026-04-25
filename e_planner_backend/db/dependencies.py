from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from starlette.requests import Request


async def get_db_session(request: Request) -> AsyncGenerator[AsyncSession]:
    """
    Create and get database session.

    :param request: current request.
    :yield: database session.
    """
    session: AsyncSession = request.app.state.db_session_factory()

    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    else:
        await session.commit()
    finally:
        await session.close()


def get_db_session_factory(
    request: Request,
) -> async_sessionmaker[AsyncSession]:
    """Get the application-wide async session factory.

    :param request: current request.
    :return: application-wide async_sessionmaker.
    """
    factory: async_sessionmaker[AsyncSession] = request.app.state.db_session_factory
    return factory
