from datetime import datetime
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from server.Auth.auth_dependencies import get_current_user
from server.Controllers.history_task_controller import history_task_router
from server.DB.dependencies import get_history_task_service
from server.Models import Enams
from server.Models.user import User


class HistoryServiceStub:
    def __init__(self):
        self.call = None

    def get_history_by_task(self, task_id, current_user):
        self.call = (task_id, current_user)
        return []


def make_user(role):
    return User(
        id=uuid4(),
        username=f"history-controller-{role.value}",
        password="test-password",
        role=role,
        name="History Controller User",
        phone="",
    )


def test_history_route_passes_authenticated_user():
    app = FastAPI()
    admin = make_user(Enams.RoleEnum.ADMIN)
    service = HistoryServiceStub()
    task_id = uuid4()
    app.include_router(history_task_router())
    app.dependency_overrides[get_current_user] = lambda: admin
    app.dependency_overrides[get_history_task_service] = lambda: service

    with TestClient(app) as client:
        response = client.get(f"/task/{task_id}/history")

    assert response.status_code == 200
    assert response.json() == []
    assert service.call == (task_id, admin)
