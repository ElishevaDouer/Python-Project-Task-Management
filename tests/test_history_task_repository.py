from datetime import datetime, timedelta
from uuid import uuid4

from server.Models import Enams
from server.Repositories.history_task_repository import HistoryTask_Repository
from server.Repositories.orm import (
    HistoryTasksRow,
    ProjectRow,
    TaskRow,
    UserRow,
)


def create_history_context(db_session):
    now = datetime.now()
    admin = UserRow(
        id=uuid4(),
        username=f"history-admin-{uuid4()}",
        password="test-password",
        role=Enams.RoleEnum.ADMIN,
        name="History Admin",
        phone="",
    )
    db_session.add(admin)
    db_session.flush()
    project = ProjectRow(
        id=uuid4(),
        project_name=f"History project {uuid4()}",
        description="History repository test",
        created_at=now,
        admin_id=admin.id,
    )
    db_session.add(project)
    db_session.flush()
    task = TaskRow(
        id=uuid4(),
        project_id=project.id,
        title="History task",
        description="History repository task",
        priority=Enams.PriorityEnum.MEDIUM,
        status=Enams.StatusEnum.OPEN,
        created_at=now,
        due_date=now + timedelta(days=1),
        completed_at=None,
        developer_id=None,
    )
    db_session.add(task)
    db_session.commit()
    return admin, task


def test_history_repository_returns_records_in_chronological_order(db_session):
    admin, task = create_history_context(db_session)
    repository = HistoryTask_Repository(db_session)
    created_at = datetime.now()

    db_session.add_all(
        [
            HistoryTasksRow(
                id=uuid4(),
                task_id=task.id,
                user_id=admin.id,
                field=Enams.FieldsEnum.STATUS,
                old_value="open",
                new_value="in_progress",
                created_at=created_at + timedelta(seconds=1),
            ),
            HistoryTasksRow(
                id=uuid4(),
                task_id=task.id,
                user_id=admin.id,
                field=Enams.FieldsEnum.TITLE,
                old_value="Old title",
                new_value="New title",
                created_at=created_at,
            ),
        ]
    )
    db_session.commit()

    history = repository.get_history_by_task(task.id)

    assert [record.field for record in history] == [
        Enams.FieldsEnum.TITLE,
        Enams.FieldsEnum.STATUS,
    ]
    assert all(record.user_name == "History Admin" for record in history)
    assert history[1].old_display_value == "פתוחה"
    assert history[1].new_display_value == "בעבודה"


def test_history_repository_resolves_developer_ids_to_names(db_session):
    _admin, task = create_history_context(db_session)
    developer = UserRow(
        id=uuid4(),
        username=f"history-developer-{uuid4()}",
        password="hashed",
        role=Enams.RoleEnum.DEVELOPER,
        name="History Developer",
        phone="",
    )
    db_session.add(developer)
    db_session.flush()
    db_session.add(
        HistoryTasksRow(
            id=uuid4(),
            task_id=task.id,
            user_id=developer.id,
            field=Enams.FieldsEnum.DEVELOPER,
            old_value="unassigned",
            new_value=str(developer.id),
            created_at=datetime.now(),
        )
    )
    db_session.commit()

    [record] = HistoryTask_Repository(db_session).get_history_by_task(task.id)

    assert record.user_name == "History Developer"
    assert record.old_display_value == "לא משויך"
    assert record.new_display_value == "History Developer"


def test_history_repository_returns_empty_list_when_none_exist(db_session):
    _admin, task = create_history_context(db_session)

    assert HistoryTask_Repository(db_session).get_history_by_task(task.id) == []
