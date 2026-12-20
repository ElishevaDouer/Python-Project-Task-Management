from datetime import datetime, timedelta
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from server.Auth.auth_dependencies import get_current_user
from server.Controllers.project_controller import project_router
from server.DB.dependencies import get_project_service
from server.Exceptions.handlers import register_exception_handlers
from server.Models import Enams
from server.Models.user import User
from server.Repositories.orm import TaskRow
from server.Repositories.project_repository import Project_Repository
from server.Repositories.user_repository import User_Repository
from server.Services.project_service import Project_Service


@pytest.fixture
def project_client(session_factory):
    session = session_factory()
    users = {}
    try:
        for role in Enams.RoleEnum:
            user = User(
                username=f"test-{role.value}",
                password="hashed-password",
                role=role,
                name=f"Test {role.value}",
                phone="0000000000",
            )
            User_Repository(session).add_user_(user)
            users[role.value] = user
    finally:
        session.close()

    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(project_router())

    def override_project_service():
        db: Session = session_factory()
        try:
            yield Project_Service(Project_Repository(db))
        finally:
            db.close()

    def override_current_user(request: Request):
        role = request.headers.get("x-test-role", Enams.RoleEnum.ADMIN.value)
        return users[role]

    app.dependency_overrides[get_project_service] = override_project_service
    app.dependency_overrides[get_current_user] = override_current_user
    with TestClient(app) as client:
        yield client, session_factory, users
    app.dependency_overrides.clear()


def project_payload(name="Project one", description="Project description"):
    return {"project_name": name, "description": description}


def test_admin_can_use_all_project_endpoints(project_client):
    client, _session_factory, admin_users = project_client

    assert client.get("/projects/get_all").status_code == 200
    assert client.get("/projects/get_all").json() == []

    created = client.post(
        "/projects/add",
        json={
            **project_payload(),
            "admin_id": str(uuid4()),
        },
    )
    assert created.status_code == 201
    project_data = created.json()
    project_id = project_data["id"]
    assert project_data["admin_id"] == str(admin_users["admin"].id)

    listed = client.get("/projects/get_all")
    assert listed.status_code == 200
    assert [project["id"] for project in listed.json()] == [project_id]

    fetched = client.get(f"/projects/get/{project_id}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == project_id

    updated = client.put(
        f"/projects/update/{project_id}",
        json={"project_name": "Updated project"},
    )
    assert updated.status_code == 200
    assert updated.json()["project_name"] == "Updated project"
    assert updated.json()["description"] == "Project description"

    deleted = client.delete(f"/projects/delete/{project_id}")
    assert deleted.status_code == 204
    assert deleted.content == b""
    assert client.get(f"/projects/get/{project_id}").status_code == 404


@pytest.mark.parametrize("role", ["admin", "viewer"])
def test_admin_and_viewer_can_read_projects(project_client, role):
    client, _session_factory, users = project_client
    created = client.post("/projects/add", json=project_payload())
    assert created.status_code == 201
    project_id = created.json()["id"]

    headers = {"x-test-role": role}
    assert client.get("/projects/get_all", headers=headers).status_code == 200
    assert client.get(
        f"/projects/get/{project_id}", headers=headers
    ).status_code == 200


def test_viewer_cannot_create_update_or_delete_projects(project_client):
    client, _session_factory, _users = project_client
    created = client.post("/projects/add", json=project_payload())
    project_id = created.json()["id"]
    headers = {"x-test-role": "viewer"}

    assert client.post(
        "/projects/add",
        json=project_payload("Viewer project"),
        headers=headers,
    ).status_code == 403
    assert client.put(
        f"/projects/update/{project_id}",
        json={"description": "Not allowed"},
        headers=headers,
    ).status_code == 403
    assert client.delete(
        f"/projects/delete/{project_id}",
        headers=headers,
    ).status_code == 403


def test_developer_can_read_but_not_manage_projects(project_client):
    client, _session_factory, _users = project_client
    created = client.post("/projects/add", json=project_payload())
    assert created.status_code == 201
    project_id = created.json()["id"]
    headers = {"x-test-role": "developer"}

    assert client.get("/projects/get_all", headers=headers).status_code == 200
    assert client.get(
        f"/projects/get/{project_id}", headers=headers
    ).status_code == 200
    assert client.post(
        "/projects/add",
        json=project_payload(),
        headers=headers,
    ).status_code == 403
    assert client.put(
        f"/projects/update/{project_id}",
        json={"project_name": "Not allowed"},
        headers=headers,
    ).status_code == 403
    assert client.delete(
        f"/projects/delete/{project_id}",
        headers=headers,
    ).status_code == 403


def test_unknown_project_returns_404_for_get_update_and_delete(project_client):
    client, _session_factory, _users = project_client
    project_id = uuid4()

    assert client.get(f"/projects/get/{project_id}").status_code == 404
    assert client.put(
        f"/projects/update/{project_id}",
        json={"project_name": "Updated"},
    ).status_code == 404
    assert client.delete(f"/projects/delete/{project_id}").status_code == 404


def test_duplicate_project_name_returns_409(project_client):
    client, _session_factory, _users = project_client

    assert client.post("/projects/add", json=project_payload()).status_code == 201
    duplicate = client.post("/projects/add", json=project_payload())

    assert duplicate.status_code == 409
    assert duplicate.json() == {
        "detail": "A project with this name already exists"
    }


def test_delete_project_with_tasks_returns_409(project_client):
    client, session_factory, users = project_client
    created = client.post("/projects/add", json=project_payload())
    project_id = created.json()["id"]
    now = datetime.now()

    session = session_factory()
    try:
        session.add(
            TaskRow(
                id=uuid4(),
                project_id=UUID(project_id),
                title="Referenced task",
                description="Task prevents project deletion",
                priority=Enams.PriorityEnum.MEDIUM.value,
                status=Enams.StatusEnum.OPEN,
                created_at=now,
                due_date=now + timedelta(days=1),
                completed_at=now,
                developer_id=users["admin"].id,
            )
        )
        session.commit()
    finally:
        session.close()

    response = client.delete(f"/projects/delete/{project_id}")

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Cannot delete a project that has tasks"
    }
