from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from server.Models import Enams
from server.Models.history_task import HistoryTask, HistoryTaskForbidden
from server.Models.task import Task, TaskNotFound
from server.Models.user import User
from server.Services.history_task_service import HistoryTask_Service


class HistoryRepositoryStub:
    def __init__(self, records=None):
        self.records = records or []

    def get_history_by_task(self, task_id):
        return [record for record in self.records if record.task_id == task_id]


class TaskRepositoryStub:
    def __init__(self, task):
        self.task = task

    def get_task(self, task_id):
        return self.task if self.task.id == task_id else None


def make_user(role, user_id=None):
    return User(
        id=user_id or uuid4(),
        username=f"history-{role.value}",
        password="test-password",
        role=role,
        name="History User",
        phone="",
    )


def make_task(developer_id=None):
    now = datetime.now()
    return Task(
        id=uuid4(),
        project_id=uuid4(),
        title="History task",
        description="History service task",
        priority=Enams.PriorityEnum.MEDIUM,
        status=Enams.StatusEnum.OPEN,
        created_at=now,
        due_date=now + timedelta(days=1),
        developer_id=developer_id,
    )


def test_admin_can_view_task_history():
    task = make_task()
    record = HistoryTask(
        id=uuid4(),
        task_id=task.id,
        user_id=uuid4(),
        field=Enams.FieldsEnum.STATUS,
        old_value="open",
        new_value="in_progress",
        created_at=datetime.now(),
        user_name="מנהל מערכת",
        old_display_value="פתוחה",
        new_display_value="בעבודה",
    )
    service = HistoryTask_Service(
        HistoryRepositoryStub([record]),
        TaskRepositoryStub(task),
    )

    result = service.get_history_by_task(task.id, make_user(Enams.RoleEnum.ADMIN))

    assert len(result) == 1
    assert result[0].task_id == task.id
    assert result[0].user_name == "מנהל מערכת"
    assert result[0].old_display_value == "פתוחה"
    assert result[0].new_display_value == "בעבודה"


def test_assigned_developer_can_view_history():
    developer = make_user(Enams.RoleEnum.DEVELOPER)
    task = make_task(developer.id)
    service = HistoryTask_Service(
        HistoryRepositoryStub(),
        TaskRepositoryStub(task),
    )

    assert service.get_history_by_task(task.id, developer) == []


def test_unassigned_open_task_is_visible_to_developer_but_viewer_is_forbidden():
    task = make_task()
    service = HistoryTask_Service(
        HistoryRepositoryStub(),
        TaskRepositoryStub(task),
    )

    assert service.get_history_by_task(
        task.id,
        make_user(Enams.RoleEnum.DEVELOPER),
    ) == []

    with pytest.raises(HistoryTaskForbidden):
        service.get_history_by_task(
            task.id,
            make_user(Enams.RoleEnum.VIEWER),
        )


def test_history_requires_existing_task():
    missing_id = uuid4()
    service = HistoryTask_Service(
        HistoryRepositoryStub(),
        TaskRepositoryStub(make_task()),
    )

    with pytest.raises(TaskNotFound):
        service.get_history_by_task(
            missing_id,
            make_user(Enams.RoleEnum.ADMIN),
        )
