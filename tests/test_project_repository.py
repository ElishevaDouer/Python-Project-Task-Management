from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from server.Models import Enams
from server.Models.project import Project, ProjectAlreadyExists, ProjectInUse
from server.Models.project import ProjectNotFound
from server.Repositories.orm import ProjectRow, TaskRow, UserRow
from server.Repositories.project_repository import Project_Repository


def add_admin(db_session):
    admin_id = uuid4()
    db_session.add(
        UserRow(
            id=admin_id,
            username=f"admin-{admin_id}",
            password="hashed-password",
            role=Enams.RoleEnum.ADMIN,
            name="Test Admin",
            phone="0000000000",
        )
    )
    db_session.commit()
    return admin_id


def make_project(admin_id, project_name="Test project", project_id=None):
    return Project(
        id=project_id or uuid4(),
        project_name=project_name,
        description="Project description",
        created_at=datetime.now(),
        admin_id=admin_id,
    )


def test_add_get_all_update_and_delete_project(db_session):
    admin_id = add_admin(db_session)
    repository = Project_Repository(db_session)
    project = make_project(admin_id)

    created = repository.add_project(project)

    assert created == project
    assert created.admin_name == "Test Admin"
    assert repository.get_project(project.id) == project
    assert repository.get_project(project.id).admin_name == "Test Admin"
    assert repository.get_all_project() == [project]

    updated = Project(
        id=project.id,
        project_name="Updated project",
        description="Updated description",
        created_at=project.created_at,
        admin_id=admin_id,
    )
    saved = repository.update_project(updated)

    assert saved == updated
    assert saved.admin_name == "Test Admin"
    assert repository.get_project(project.id) == updated

    deleted = repository.delete_project(project.id)

    assert deleted == updated
    assert repository.get_project(project.id) is None
    assert repository.get_all_project() == []


def test_add_duplicate_project_name_raises_and_rolls_back(db_session):
    admin_id = add_admin(db_session)
    repository = Project_Repository(db_session)
    original = make_project(admin_id, project_name="Duplicate name")
    repository.add_project(original)

    with pytest.raises(ProjectAlreadyExists):
        repository.add_project(
            make_project(admin_id, project_name="Duplicate name")
        )

    assert repository.get_all_project() == [original]


def test_update_to_existing_project_name_raises_and_rolls_back(db_session):
    admin_id = add_admin(db_session)
    repository = Project_Repository(db_session)
    first = make_project(admin_id, project_name="First project")
    second = make_project(admin_id, project_name="Second project")
    repository.add_project(first)
    repository.add_project(second)

    first.project_name = second.project_name
    with pytest.raises(ProjectAlreadyExists):
        repository.update_project(first)

    assert repository.get_project(first.id).project_name == "First project"
    assert repository.get_project(second.id).project_name == "Second project"


def test_delete_project_with_tasks_is_blocked_and_rolled_back(db_session):
    admin_id = add_admin(db_session)
    repository = Project_Repository(db_session)
    project = repository.add_project(make_project(admin_id))
    now = datetime.now()

    db_session.add(
        TaskRow(
            id=uuid4(),
            project_id=project.id,
            title="Referenced task",
            description="Task prevents project deletion",
            priority=Enams.PriorityEnum.MEDIUM.value,
            status=Enams.StatusEnum.OPEN,
            created_at=now,
            due_date=now + timedelta(days=1),
            completed_at=now,
            developer_id=admin_id,
        )
    )
    db_session.commit()

    with pytest.raises(ProjectInUse):
        repository.delete_project(project.id)

    assert repository.get_project(project.id) == project
    assert db_session.query(TaskRow).filter_by(project_id=project.id).count() == 1


def test_delete_unknown_project_raises_not_found(db_session):
    repository = Project_Repository(db_session)

    with pytest.raises(ProjectNotFound):
        repository.delete_project(uuid4())
