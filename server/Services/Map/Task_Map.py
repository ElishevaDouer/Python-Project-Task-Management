from datetime import datetime
from uuid import UUID, uuid4

from server.Models.task import Task
from server.Repositories.orm import TaskRow
from server.Schemas.task_schema import TaskIn, TaskOut
from server.Models import Enams


def Task_in_to_Task(task_in: TaskIn) -> Task:
    return Task(
        id=uuid4(),
        project_id=task_in.project_id,
        title=task_in.title,
        description=task_in.description,
        priority=task_in.priority,
        status=Enams.StatusEnum.OPEN,
        created_at=datetime.now(),
        due_date=task_in.due_date,
        completed_at=None,
        developer_id=task_in.developer_id,
    )


def Task_row_to_Task(row: TaskRow) -> Task:
    return Task(
        id=row.id,
        project_id=row.project_id,
        title=row.title,
        description=row.description,
        priority=row.priority,
        status=row.status,
        created_at=row.created_at,
        due_date=row.due_date,
        completed_at=row.completed_at,
        developer_id=row.developer_id,
        developer_name=row.developer.name if row.developer else None,
    )


def Task_to_Task_row(task: Task) -> TaskRow:
    return TaskRow(
        id=task.id,
        project_id=task.project_id,
        title=task.title,
        description=task.description,
        priority=task.priority,
        status=task.status,
        created_at=task.created_at,
        due_date=task.due_date,
        completed_at=task.completed_at,
        developer_id=task.developer_id,
    )


def Task_to_Task_out(task: Task) -> TaskOut:
    return TaskOut(
        id=task.id,
        project_id=task.project_id,
        title=task.title,
        description=task.description,
        priority=task.priority,
        status=task.status,
        created_at=task.created_at,
        due_date=task.due_date,
        completed_at=task.completed_at,
        developer_id=task.developer_id,
        developer_name=task.developer_name,
    )
