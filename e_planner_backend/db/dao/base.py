from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession


class BaseDAO[T]:
    """Data Access Object base model."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def update(self, obj: T, skip_none: bool = True, **kwargs: Any) -> T:
        """Update object fields."""
        if obj:
            for key, value in kwargs.items():
                if skip_none and value is None:
                    continue
                if hasattr(obj, key):
                    setattr(obj, key, value)
            await self.session.flush()
        return obj
