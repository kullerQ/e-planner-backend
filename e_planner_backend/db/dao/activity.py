import uuid
from collections.abc import Sequence
from datetime import date
from typing import ClassVar

from fastapi import Depends
from sqlalchemy import Integer, bindparam, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.ext.asyncio import AsyncSession

from e_planner_backend.db.dependencies import get_db_session


class ActivityDAO:
    """Data Access Object for user activity statistics."""

    HEATMAP_DAYS: ClassVar[int] = 365

    _HEATMAP_SQL: ClassVar[str] = """
        SELECT
            d::date AS date,
            COALESCE(c.count, 0)::integer AS count
        FROM generate_series(
            (now() AT TIME ZONE 'UTC')::date - make_interval(days => :days_back),
            (now() AT TIME ZONE 'UTC')::date,
            INTERVAL '1 day'
        ) AS d
        LEFT JOIN (
            SELECT
                (completed_at AT TIME ZONE 'UTC')::date AS date,
                COUNT(*) AS count
            FROM tasks
            WHERE user_id = :user_id
              AND completed_at IS NOT NULL
            GROUP BY 1
        ) c ON c.date = d::date
        ORDER BY d ASC
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_completion_heatmap(
        self, user_id: uuid.UUID
    ) -> Sequence[tuple[date, int]]:
        """Return per-day completion counts for the trailing heatmap window."""
        stmt = text(self._HEATMAP_SQL).bindparams(
            bindparam("days_back", type_=Integer),
            bindparam("user_id", type_=PG_UUID(as_uuid=True)),
        )

        result = await self.session.execute(
            stmt,
            {"days_back": self.HEATMAP_DAYS - 1, "user_id": user_id},
        )
        return [(row["date"], int(row["count"])) for row in result.mappings().all()]


def get_activity_dao(
    session: AsyncSession = Depends(get_db_session),
) -> ActivityDAO:
    """Dependency to get ActivityDAO instance."""
    return ActivityDAO(session)
