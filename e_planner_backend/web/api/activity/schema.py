from datetime import date

from pydantic import BaseModel, ConfigDict


class ActivityDayResponse(BaseModel):
    """Single day entry in the task completion heatmap."""

    model_config = ConfigDict(from_attributes=True)

    date: date
    count: int
