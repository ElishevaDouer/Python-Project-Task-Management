from datetime import datetime, timedelta
from uuid import uuid4

from server.Models.Enams import RoleEnum, StatusEnum
from server.Repositories.orm import ProjectRow, TaskRow, UserRow
from server.Schemas.task_schema import TaskIn, TaskOut
from server.Services.Map.Task_Map import Task_in_to_Task, Task_row_to_Task


def test_task_input_allows_unassigned_task():
    task_in = TaskIn(
        project_id=uuid4(),
        title="Open task",
        description="Available to claim",
        priority="medium",
        status=StatusEnum.OPEN,
        due_date=datetime.now() + timedelta(days=1),
    )

    task = Task_in_to_Task(task_in)

    assert task.developer_id is None
    assert task.completed_at is None


def test_task_output_allows_null_optional_fields():
    task_out = TaskOut(
        id=uuid4(),
        project_id=uuid4(),
        title="Open task",
        description="Available to claim",
        priority="medium",
        status=StatusEnum.OPEN,
        created_at=datetime.now(),
        due_date=datetime.now() + timedelta(days=1),
    )

    assert task_out.developer_id is None
    assert task_out.completed_at is None


def test_task_orm_accepts_unassigned_and_incomplete_task(db_session):
    now = datetime.now()
    admin = UserRow(
        id=uuid4(),
        username="task-test-admin",
        password="hashed",
        role=RoleEnum.ADMIN,
        name="Task Test Admin",
        phone="",
    )
    project = ProjectRow(
        id=uuid4(),
        project_name="Task optional fields test",
        description="Test project",
        created_at=now,
        admin_id=admin.id,
    )
    db_session.add(admin)
    db_session.flush()
    db_session.add(project)
    db_session.commit()

    row = TaskRow(
        id=uuid4(),
        project_id=project.id,
        title="Open task",
        description="Available to claim",
        priority="medium",
        status=StatusEnum.OPEN,
        created_at=datetime.now(),
        due_date=datetime.now() + timedelta(days=1),
        completed_at=None,
        developer_id=None,
    )

    db_session.add(row)
    db_session.commit()

    stored = db_session.get(TaskRow, row.id)
    task = Task_row_to_Task(stored)

    assert task.developer_id is None
    assert task.completed_at is None
    assert stored.project == project
    assert stored.developer is None
    assert row in project.tasks
