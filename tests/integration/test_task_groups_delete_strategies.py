from fastapi import status
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from e_planner_backend.db.models.task import Task
from e_planner_backend.db.models.task_group import TaskGroup


async def test_delete_group_delete_tasks_strategy_soft_deletes_child_tasks(
    client: AsyncClient,
    dbsession: AsyncSession,
    auth_headers: dict[str, str],
    first_user_groups: list[TaskGroup],
    first_user_active_tasks: list[Task],
) -> None:
    """delete_tasks strategy must soft-delete child tasks, not merely un-group them.

    Expected to FAIL until TaskGroupDAO.delete is fully implemented (the TODO branch).

    :param client: Async HTTP client for API calls.
    :param dbsession: Direct DB session for post-request assertions.
    :param auth_headers: Authorization headers for the first user.
    :param first_user_groups: Seeded groups for the first user.
    :param first_user_active_tasks: Seeded active tasks, some assigned to first group.
    """
    target_group = first_user_groups[0]

    child_task_ids = [
        t.id for t in first_user_active_tasks if t.group_id == target_group.id
    ]
    assert child_task_ids, "Fixture must contain at least one task in the target group"

    response = await client.delete(
        f"/api/groups/{target_group.id}",
        headers=auth_headers,
        params={"strategy": "delete_tasks"},
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT

    result = await dbsession.execute(select(Task).where(Task.id.in_(child_task_ids)))
    tasks = result.scalars().all()

    assert all(t.is_deleted for t in tasks), (
        "All child tasks must be soft-deleted after delete_tasks strategy"
    )
