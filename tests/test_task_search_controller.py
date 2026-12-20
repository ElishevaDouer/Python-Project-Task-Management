from datetime import date
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from server.Auth.auth_dependencies import get_current_user
from server.Controllers.task_controller import task_router
from server.DB.dependencies import get_task_service
from server.Models import Enams
from server.Models.user import User


class SearchServiceStub:
    def __init__(self):
        self.call = None

    def search_tasks(self, **kwargs):
        self.call = kwargs
        return []


def test_tasks_route_passes_all_search_filters():
    app = FastAPI()
    admin = User(
        id=uuid4(),
        username="task-search-admin",
        password="test-password",
        role=Enams.RoleEnum.ADMIN,
        name="Task Search Admin",
        phone="",
    )
    service = SearchServiceStub()
    developer_id = uuid4()
    project_id = uuid4()
    app.include_router(task_router())
    app.dependency_overrides[get_current_user] = lambda: admin
    app.dependency_overrides[get_task_service] = lambda: service

    with TestClient(app) as client:
        response = client.get(
            "/task/get_all",
            params={
                "search": "login",
                "status": "in_progress",
                "priority": "high",
                "developer_id": str(developer_id),
                "project_id": str(project_id),
                "due_date": "2026-12-25",
            },
        )

    assert response.status_code == 200
    assert service.call == {
        "current_user": admin,
        "search": "login",
        "status": Enams.StatusEnum.IN_PROGRESS,
        "priority": Enams.PriorityEnum.HIGH,
        "developer_id": developer_id,
        "project_id": project_id,
        "due_date": date(2026, 12, 25),
    }
