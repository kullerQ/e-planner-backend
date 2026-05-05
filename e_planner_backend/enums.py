from enum import StrEnum


class TaskStatus(StrEnum):
    """Task status enum."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DELAYED = "delayed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TaskPriority(StrEnum):
    """Task priority enum."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class WeekStartsOn(StrEnum):
    """Week starts on enum."""

    MONDAY = "monday"
    SUNDAY = "sunday"


class GroupDeleteStrategy(StrEnum):
    """Group delete strategy enum."""

    UNGROUP = "ungroup"
    DELETE_TASKS = "delete_tasks"


class LanguageCode(StrEnum):
    """Language code enum."""

    EN = "en-US"
    PL = "pl-PL"
