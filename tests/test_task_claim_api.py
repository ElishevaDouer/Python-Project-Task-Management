from datetime import datetime, timedelta
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from server.Auth.auth_dependencies import get_current_user
from server.Controllers.task_controller import task_router
from server.DB.dependencies import get_task_service
from server.Exceptions.handlers import register_exception_handlers
from server.Models import Enams
from server.Models.task import Task
from server.Models.user import User
from server.Services.task_service import Task_Service


class ClaimRepository:
    def __init__(self, task):
        self.task = task

    def claim_task(self, task_id, developer_id):
        self.task.developer_id = developer_id
        self.task.status = Enams.StatusEnum.IN_PROGRESS
        return self.task


def make_task():
    now = datetime.now()
    return Task(
        id=uuid4(),
        project_id=uuid4(),
        title="Claimable task",
        description="Task for API claim test",
        priority=Enams.PriorityEnum.MEDIUM,
        status=Enams.StatusEnum.OPEN,
        created_at=now,
        due_date=now + timedelta(days=1),
    )


def make_user(role):
    return User(
        id=uuid4(),
        username="claim-test-user",
        password="hashed",
        role=role,
        name="Claim Test User",
        phone="",
    )


def test_developer_can_claim_task_through_api():
    task = make_task()
    developer = make_user(Enams.RoleEnum.DEVELOPER)
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(task_router())
    app.dependency_overrides[get_current_user] = lambda: developer
    app.dependency_overrides[get_task_service] = lambda: Task_Service(
        ClaimRepository(task)
    )

    with TestClient(app) as client:
        response = client.post(f"/task/claim/{task.id}")

    assert response.status_code == 200
    assert response.json()["developer_id"] == str(developer.id)
    assert response.json()["status"] == Enams.StatusEnum.IN_PROGRESS.value


def test_non_developer_cannot_claim_task_through_api():
    task = make_task()
    viewer = make_user(Enams.RoleEnum.VIEWER)
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(task_router())
    app.dependency_overrides[get_current_user] = lambda: viewer
    app.dependency_overrides[get_task_service] = lambda: Task_Service(
        ClaimRepository(task)
    )

    with TestClient(app) as client:
        response = client.post(f"/task/claim/{task.id}")

    assert response.status_code == 403
