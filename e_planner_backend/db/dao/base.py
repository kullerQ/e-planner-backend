from typing import Any, ClassVar

from sqlalchemy.ext.asyncio import AsyncSession


class BaseDAO[T]:
    """Data Access Object base model."""

    #: Whitelist of fields that update is allowed to mutate. Subclasses
    #: must override this; passing any other key to update raises
    #: ValueError to fail loudly on schema/DAO drift.
    UPDATABLE_FIELDS: ClassVar[frozenset[str]] = frozenset()

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def update(self, obj: T, skip_none: bool = True, **kwargs: Any) -> T:
        """Update object fields restricted to UPDATABLE_FIELDS."""
        if obj is None:
            return obj
        unknown = set(kwargs) - self.UPDATABLE_FIELDS
        if unknown:
            raise ValueError(
                f"{type(self).__name__}.update received unknown fields: "
                f"{sorted(unknown)}"
            )
        for key, value in kwargs.items():
            if skip_none and value is None:
                continue
            setattr(obj, key, value)
        await self.session.flush()
        return obj
