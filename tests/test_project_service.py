from datetime import datetime
from uuid import uuid4

import pytest

from server.Models import Enams
from server.Models.project import Project, ProjectNotFound
from server.Models.user import User
from server.Schemas.project_schema import ProjectIn, ProjectOut, ProjectUpdate
from server.Services.project_service import Project_Service


class InMemoryProjectRepository:
    def __init__(self, projects=None):
        self.projects = {project.id: project for project in projects or []}

    def get_project(self, project_id):
        return self.projects.get(project_id)

    def get_all_project(self):
        return list(self.projects.values())

    def add_project(self, project):
        self.projects[project.id] = project
        return project

    def update_project(self, project):
        self.projects[project.id] = project
        return project

    def delete_project(self, project_id):
        project = self.projects.pop(project_id, None)
        if project is None:
            raise ProjectNotFound(project_id)
        return project


def make_user(user_id=None):
    return User(
        id=user_id or uuid4(),
        username="test-admin",
        password="hashed-password",
        role=Enams.RoleEnum.ADMIN,
        name="Test Admin",
        phone="0000000000",
    )


def make_project(admin_id):
    return Project(
        id=uuid4(),
        project_name="Original name",
        description="Original description",
        admin_id=admin_id,
        created_at=datetime.now(),
    )


def test_get_project_returns_project_out():
    project = make_project(uuid4())
    service = Project_Service(InMemoryProjectRepository([project]))

    result = service.get_project(project.id)

    assert isinstance(result, ProjectOut)
    assert result.id == project.id
    assert result.project_name == project.project_name
    assert result.admin_id == project.admin_id


def test_get_all_projects_returns_project_out_list():
    projects = [make_project(uuid4()), make_project(uuid4())]
    service = Project_Service(InMemoryProjectRepository(projects))

    result = service.get_all_projects()

    assert all(isinstance(project, ProjectOut) for project in result)
    assert {project.id for project in result} == {project.id for project in projects}


def test_add_project_uses_authenticated_user_as_admin():
    admin = make_user()
    repository = InMemoryProjectRepository()
    service = Project_Service(repository)

    result = service.add_project(
        ProjectIn(project_name="New project", description="Description"),
        admin,
    )

    assert isinstance(result, ProjectOut)
    assert result.admin_id == admin.id
    assert repository.get_project(result.id).admin_id == admin.id


def test_update_project_changes_only_provided_fields():
    project = make_project(uuid4())
    repository = InMemoryProjectRepository([project])
    service = Project_Service(repository)

    result = service.update_project(
        project.id,
        ProjectUpdate(project_name="Updated name"),
    )

    assert result.project_name == "Updated name"
    assert result.description == "Original description"
    assert result.admin_id == project.admin_id
    assert result.created_at == project.created_at


def test_get_and_update_missing_project_raise_not_found():
    service = Project_Service(InMemoryProjectRepository())
    missing_id = uuid4()

    with pytest.raises(ProjectNotFound):
        service.get_project(missing_id)
    with pytest.raises(ProjectNotFound):
        service.update_project(missing_id, ProjectUpdate(description="Updated"))
