"""Shared fixtures for task-domain contract tests."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from e_planner_backend.db.models.tag import Tag
from e_planner_backend.db.models.task import Task
from e_planner_backend.db.models.task_group import TaskGroup
from e_planner_backend.db.models.task_tag import TaskTag
from e_planner_backend.enums import TaskPriority, TaskStatus


@pytest.fixture
def auth_headers(user_token: str) -> dict[str, str]:
    """Authorization header for the first user."""
    return {"Authorization": f"Bearer {user_token}"}


@pytest.fixture
def second_auth_headers(second_user_token: str) -> dict[str, str]:
    """Authorization header for the second user."""
    return {"Authorization": f"Bearer {second_user_token}"}


@pytest.fixture
def task_dates() -> dict[str, datetime]:
    """Shared timestamps used by task fixtures."""
    now = datetime.now(UTC).replace(microsecond=0)
    return {
        "now": now,
        "before_2025_01_01": datetime(2024, 12, 31, 9, 0, tzinfo=UTC),
        "after_2025_01_01": datetime(2025, 1, 2, 9, 0, tzinfo=UTC),
        "today_morning": now.replace(hour=9, minute=0, second=0),
        "deleted_8_days_ago": now - timedelta(days=8),
        "deleted_2_days_ago": now - timedelta(days=2),
    }


@pytest.fixture
async def first_user_groups(
    dbsession: AsyncSession,
    registered_user: Any,
) -> list[TaskGroup]:
    """Create two ordered groups for the first user."""
    groups = [
        TaskGroup(
            user_id=registered_user.id,
            name="Planning",
            color_hex="#00AA55",
            order=1,
        ),
        TaskGroup(
            user_id=registered_user.id,
            name="Work",
            color_hex="#1166CC",
            order=2,
        ),
    ]
    dbsession.add_all(groups)
    await dbsession.flush()
    return groups


@pytest.fixture
async def second_user_group(
    dbsession: AsyncSession,
    second_registered_user: Any,
) -> TaskGroup:
    """Create one group for the second user."""
    group = TaskGroup(
        user_id=second_registered_user.id,
        name="Private",
        color_hex="#AA2211",
        order=1,
    )
    dbsession.add(group)
    await dbsession.flush()
    return group


@pytest.fixture
async def first_user_tags(
    dbsession: AsyncSession,
    registered_user: Any,
) -> list[Tag]:
    """Create tags for the first user."""
    tags = [
        Tag(user_id=registered_user.id, name="backend"),
        Tag(user_id=registered_user.id, name="urgent"),
    ]
    dbsession.add_all(tags)
    await dbsession.flush()
    return tags


@pytest.fixture
async def second_user_tag(
    dbsession: AsyncSession,
    second_registered_user: Any,
) -> Tag:
    """Create a tag for the second user."""
    tag = Tag(user_id=second_registered_user.id, name="private-tag")
    dbsession.add(tag)
    await dbsession.flush()
    return tag


@pytest.fixture
async def first_user_active_tasks(
    dbsession: AsyncSession,
    registered_user: Any,
    first_user_groups: list[TaskGroup],
    task_dates: dict[str, datetime],
) -> list[Task]:
    """Create active tasks for the first user."""
    tasks = [
        Task(
            user_id=registered_user.id,
            title="Plan sprint goals",
            status=TaskStatus.TODO,
            priority=TaskPriority.MEDIUM,
            group_id=first_user_groups[0].id,
            due_date=task_dates["before_2025_01_01"],
            notes="- [ ] Clarify backlog",
        ),
        Task(
            user_id=registered_user.id,
            title="Implement API endpoint",
            status=TaskStatus.IN_PROGRESS,
            priority=TaskPriority.HIGH,
            group_id=None,
            due_date=task_dates["after_2025_01_01"],
            notes=None,
        ),
        Task(
            user_id=registered_user.id,
            title="Ship release candidate",
            status=TaskStatus.DELAYED,
            priority=TaskPriority.CRITICAL,
            group_id=first_user_groups[1].id,
            due_date=task_dates["today_morning"],
            notes="- [x] Smoke test",
        ),
    ]
    dbsession.add_all(tasks)
    await dbsession.flush()
    return tasks


@pytest.fixture
async def first_user_soft_deleted_task(
    dbsession: AsyncSession,
    registered_user: Any,
    task_dates: dict[str, datetime],
) -> Task:
    """Create a soft-deleted task for the first user."""
    task = Task(
        user_id=registered_user.id,
        title="Archived item",
        status=TaskStatus.IN_PROGRESS,
        priority=TaskPriority.HIGH,
        deleted_at=task_dates["deleted_2_days_ago"],
        deleted_auto_at=task_dates["deleted_2_days_ago"] + timedelta(days=7),
    )
    dbsession.add(task)
    await dbsession.flush()
    return task


@pytest.fixture
async def first_user_completed_deleted_task(
    dbsession: AsyncSession,
    registered_user: Any,
    task_dates: dict[str, datetime],
) -> Task:
    """Create completed+deleted task for activity and purge tests."""
    task = Task(
        user_id=registered_user.id,
        title="Completed and deleted",
        status=TaskStatus.COMPLETED,
        priority=TaskPriority.LOW,
        completed_at=task_dates["deleted_8_days_ago"] + timedelta(hours=1),
        deleted_at=task_dates["deleted_8_days_ago"],
        deleted_auto_at=task_dates["deleted_8_days_ago"] + timedelta(days=7),
    )
    dbsession.add(task)
    await dbsession.flush()
    return task


@pytest.fixture
async def second_user_tasks(
    dbsession: AsyncSession,
    second_registered_user: Any,
    second_user_group: TaskGroup,
    task_dates: dict[str, datetime],
) -> list[Task]:
    """Create tasks for second user for IDOR and filtering checks."""
    tasks = [
        Task(
            user_id=second_registered_user.id,
            title="Other user's active task",
            status=TaskStatus.IN_PROGRESS,
            priority=TaskPriority.HIGH,
            group_id=second_user_group.id,
            due_date=task_dates["after_2025_01_01"],
        ),
        Task(
            user_id=second_registered_user.id,
            title="Other user's deleted task",
            status=TaskStatus.TODO,
            priority=TaskPriority.MEDIUM,
            deleted_at=task_dates["deleted_2_days_ago"],
            deleted_auto_at=task_dates["deleted_2_days_ago"] + timedelta(days=7),
        ),
    ]
    dbsession.add_all(tasks)
    await dbsession.flush()
    return tasks


@pytest.fixture
async def first_user_task_with_tags(
    dbsession: AsyncSession,
    first_user_active_tasks: list[Task],
    first_user_tags: list[Tag],
) -> Task:
    """Attach tags to first active task and return it."""
    associations = [
        TaskTag(task_id=first_user_active_tasks[0].id, tag_id=first_user_tags[0].id),
        TaskTag(task_id=first_user_active_tasks[0].id, tag_id=first_user_tags[1].id),
    ]
    dbsession.add_all(associations)
    await dbsession.flush()
    return first_user_active_tasks[0]
