from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from server.Models.Enams import (
    FieldsEnum,
    PriorityEnum,
    RoleEnum,
    StatusEnum,
)
from server.Models.project import ProjectNotFound
from server.Models.task import (
    Task,
    TaskAssignmentImmutable,
    TaskInvalidTransition,
    TaskNotClaimable,
    TaskNotFound,
)
from server.Models.user import UserNotFound
from server.Repositories.orm import (
    CommentRow,
    HistoryTasksRow,
    ProjectRow,
    UserRow,
)
from server.Repositories.task_repository import Task_Repository


def make_task(project_id, developer_id=None):
    now = datetime.now()
    return Task(
        id=uuid4(),
        project_id=project_id,
        title="Repository task",
        description="Task created in repository test",
        priority=PriorityEnum.MEDIUM,
        status=StatusEnum.OPEN,
        created_at=now,
        due_date=now + timedelta(days=7),
        completed_at=None,
        developer_id=developer_id,
    )


def add_users_and_project(db_session):
    now = datetime.now()
    admin = UserRow(
        id=uuid4(),
        username=f"task-admin-{uuid4()}",
        password="hashed",
        role=RoleEnum.ADMIN,
        name="Task Admin",
        phone="",
    )
    developer = UserRow(
        id=uuid4(),
        username=f"task-developer-{uuid4()}",
        password="hashed",
        role=RoleEnum.DEVELOPER,
        name="Task Developer",
        phone="",
    )
    db_session.add_all([admin, developer])
    db_session.flush()
    project = ProjectRow(
        id=uuid4(),
        project_name=f"Task repository project {uuid4()}",
        description="Repository test",
        created_at=now,
        admin_id=admin.id,
    )
    db_session.add(project)
    db_session.commit()
    return admin, developer, project


def test_add_get_update_and_delete_task(db_session):
    _admin, developer, project = add_users_and_project(db_session)
    repository = Task_Repository(db_session)
    task = make_task(project.id, developer.id)

    created = repository.add_task(task)
    assert repository.get_task(created.id) == created

    task.title = "Updated title"
    task.status = StatusEnum.IN_PROGRESS
    updated = repository.update_task(task)
    assert updated.title == "Updated title"
    assert updated.status == StatusEnum.IN_PROGRESS

    deleted = repository.delete_task(task.id)
    assert deleted == updated
    assert repository.get_task(task.id) is None


def test_task_queries_by_project_developer_and_unassigned(db_session):
    _admin, developer, project = add_users_and_project(db_session)
    repository = Task_Repository(db_session)

    assigned = repository.add_task(make_task(project.id, developer.id))
    unassigned = repository.add_task(make_task(project.id))

    assert assigned in repository.get_tasks_by_project(project.id)
    assert unassigned in repository.get_tasks_by_project(project.id)
    assert repository.get_tasks_by_developer(developer.id) == [assigned]
    assert repository.get_unassigned_tasks() == [unassigned]


def test_filtered_tasks_apply_combined_search_and_filters(db_session):
    _admin, developer, project = add_users_and_project(db_session)
    repository = Task_Repository(db_session)
    now = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)
    matching = make_task(project.id, developer.id)
    matching.title = "Fix login button"
    matching.description = "Update authentication screen"
    matching.priority = PriorityEnum.HIGH
    matching.status = StatusEnum.IN_PROGRESS
    matching.due_date = now + timedelta(days=3)
    repository.add_task(matching)

    non_matching = make_task(project.id)
    non_matching.title = "Database backup"
    repository.add_task(non_matching)

    results = repository.get_filtered_tasks(
        search="login",
        status=StatusEnum.IN_PROGRESS,
        priority=PriorityEnum.HIGH,
        developer_id=developer.id,
        project_id=project.id,
        due_date=matching.due_date.date(),
    )

    assert results == [matching]
    assert results[0].developer_name == "Task Developer"


def test_claim_task_assigns_developer_changes_status_and_writes_history(db_session):
    _admin, developer, project = add_users_and_project(db_session)
    repository = Task_Repository(db_session)
    task = repository.add_task(make_task(project.id))

    claimed = repository.claim_task(task.id, developer.id)

    assert claimed.developer_id == developer.id
    assert claimed.status == StatusEnum.IN_PROGRESS
    events = (
        db_session.query(HistoryTasksRow)
        .filter_by(task_id=task.id)
        .order_by(HistoryTasksRow.field)
        .all()
    )
    assert {event.field for event in events} == {
        FieldsEnum.DEVELOPER,
        FieldsEnum.STATUS,
    }
    history_by_field = {event.field: event for event in events}
    assert history_by_field[FieldsEnum.DEVELOPER].old_value == "unassigned"
    assert history_by_field[FieldsEnum.DEVELOPER].new_value == str(developer.id)
    assert history_by_field[FieldsEnum.STATUS].old_value == StatusEnum.OPEN.value
    assert (
        history_by_field[FieldsEnum.STATUS].new_value
        == StatusEnum.IN_PROGRESS.value
    )


def test_task_can_only_be_claimed_once(db_session):
    _admin, developer, project = add_users_and_project(db_session)
    repository = Task_Repository(db_session)
    task = repository.add_task(make_task(project.id))
    repository.claim_task(task.id, developer.id)

    with pytest.raises(TaskNotClaimable):
        repository.claim_task(task.id, developer.id)


def test_task_assignment_cannot_be_changed_by_generic_update(db_session):
    _admin, developer, project = add_users_and_project(db_session)
    repository = Task_Repository(db_session)
    task = repository.add_task(make_task(project.id, developer.id))
    task.developer_id = None

    with pytest.raises(TaskAssignmentImmutable):
        repository.update_task(task)


def test_transition_task_updates_status_and_records_history(db_session):
    _admin, developer, project = add_users_and_project(db_session)
    repository = Task_Repository(db_session)
    task = repository.add_task(make_task(project.id, developer.id))

    updated = repository.transition_task(
        task.id,
        developer.id,
        StatusEnum.OPEN,
        StatusEnum.IN_PROGRESS,
        expected_developer_id=developer.id,
    )

    assert updated.status == StatusEnum.IN_PROGRESS
    history = db_session.query(HistoryTasksRow).filter_by(task_id=task.id).one()
    assert history.field == FieldsEnum.STATUS
    assert history.old_value == StatusEnum.OPEN.value
    assert history.new_value == StatusEnum.IN_PROGRESS.value


def test_approve_transition_sets_completion_time(db_session):
    admin, developer, project = add_users_and_project(db_session)
    repository = Task_Repository(db_session)
    task = repository.add_task(make_task(project.id, developer.id))
    task = repository.transition_task(
        task.id,
        developer.id,
        StatusEnum.OPEN,
        StatusEnum.IN_PROGRESS,
        expected_developer_id=developer.id,
    )
    task = repository.transition_task(
        task.id,
        developer.id,
        StatusEnum.IN_PROGRESS,
        StatusEnum.AWAITING_APPROVAL,
        expected_developer_id=developer.id,
    )

    completed = repository.transition_task(
        task.id,
        admin.id,
        StatusEnum.AWAITING_APPROVAL,
        StatusEnum.COMPLETED,
    )

    assert completed.completed_at is not None


def test_return_transition_and_comment_are_saved_together(db_session):
    admin, developer, project = add_users_and_project(db_session)
    repository = Task_Repository(db_session)
    task = repository.add_task(make_task(project.id, developer.id))
    repository.transition_task(
        task.id,
        developer.id,
        StatusEnum.OPEN,
        StatusEnum.IN_PROGRESS,
        expected_developer_id=developer.id,
    )
    repository.transition_task(
        task.id,
        developer.id,
        StatusEnum.IN_PROGRESS,
        StatusEnum.AWAITING_APPROVAL,
        expected_developer_id=developer.id,
    )

    returned = repository.transition_task(
        task.id,
        admin.id,
        StatusEnum.AWAITING_APPROVAL,
        StatusEnum.RETURNED,
        comment="Please fix the issue",
    )

    comment = db_session.query(CommentRow).filter_by(task_id=task.id).one()
    assert returned.status == StatusEnum.RETURNED
    assert comment.user_id == admin.id
    assert comment.content == "Please fix the issue"


def test_transition_rejects_stale_status_and_non_owner(db_session):
    _admin, developer, project = add_users_and_project(db_session)
    repository = Task_Repository(db_session)
    task = repository.add_task(make_task(project.id, developer.id))

    with pytest.raises(TaskInvalidTransition):
        repository.transition_task(
            task.id,
            uuid4(),
            StatusEnum.IN_PROGRESS,
            StatusEnum.AWAITING_APPROVAL,
            expected_developer_id=uuid4(),
        )

    assert repository.get_task(task.id).status == StatusEnum.OPEN


def test_delete_task_removes_comments_and_history(db_session):
    _admin, developer, project = add_users_and_project(db_session)
    repository = Task_Repository(db_session)
    task = repository.add_task(make_task(project.id, developer.id))
    now = datetime.now()

    db_session.add_all(
        [
            CommentRow(
                id=uuid4(),
                content="Test comment",
                task_id=task.id,
                user_id=developer.id,
                created_at=now,
            ),
            HistoryTasksRow(
                id=uuid4(),
                task_id=task.id,
                user_id=developer.id,
                field=FieldsEnum.STATUS,
                old_value=StatusEnum.OPEN.value,
                new_value=StatusEnum.IN_PROGRESS.value,
                created_at=now,
            ),
        ]
    )
    db_session.commit()

    repository.delete_task(task.id)

    assert db_session.query(CommentRow).filter_by(task_id=task.id).count() == 0
    assert db_session.query(HistoryTasksRow).filter_by(task_id=task.id).count() == 0


def test_task_missing_reference_errors_are_specific(db_session):
    repository = Task_Repository(db_session)

    assert repository.get_task(uuid4()) is None

    with pytest.raises(TaskNotFound):
        repository.update_task(make_task(uuid4()))

    with pytest.raises(TaskNotFound):
        repository.delete_task(uuid4())

    with pytest.raises(ProjectNotFound):
        repository.add_task(make_task(uuid4()))

    _admin, _developer, project = add_users_and_project(db_session)
    with pytest.raises(UserNotFound):
        repository.add_task(make_task(project.id, uuid4()))
