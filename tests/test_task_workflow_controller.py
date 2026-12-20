from datetime import datetime, timedelta
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from server.Auth.auth_dependencies import get_current_user
from server.Controllers.task_controller import task_router
from server.DB.dependencies import get_task_service
from server.Models import Enams
from server.Models.user import User
from server.Schemas.task_schema import TaskOut


class WorkflowServiceStub:
    def __init__(self):
        self.call = None

    def _result(self, method, *args):
        self.call = (method, args)
        now = datetime.now()
        return TaskOut(
            id=args[0],
            project_id=uuid4(),
            title="Workflow task",
            description="Controller test",
            priority=Enams.PriorityEnum.MEDIUM,
            status=Enams.StatusEnum.IN_PROGRESS,
            created_at=now,
            due_date=now + timedelta(days=1),
        )

    def submit_task(self, *args):
        return self._result("submit_task", *args)

    def approve_task(self, *args):
        return self._result("approve_task", *args)

    def return_task(self, *args):
        return self._result("return_task", *args)

    def resume_task(self, *args):
        return self._result("resume_task", *args)


def make_user(role):
    return User(
        id=uuid4(),
        username=f"workflow-{role.value}",
        password="hashed",
        role=role,
        name="Workflow User",
        phone="",
    )


def make_client(user, service):
    app = FastAPI()
    app.include_router(task_router())
    app.dependency_overrides[get_current_user] = lambda: user
    app.dependency_overrides[get_task_service] = lambda: service
    return TestClient(app)


def test_developer_submit_and_resume_routes_pass_authenticated_user():
    developer = make_user(Enams.RoleEnum.DEVELOPER)
    service = WorkflowServiceStub()
    task_id = uuid4()

    with make_client(developer, service) as client:
        submit_response = client.post(f"/task/submit/{task_id}")
        assert submit_response.status_code == 200
        assert service.call == ("submit_task", (task_id, developer))

        resume_response = client.post(f"/task/resume/{task_id}")
        assert resume_response.status_code == 200
        assert service.call == ("resume_task", (task_id, developer))


def test_admin_approve_and_return_routes_pass_user_and_return_comment():
    admin = make_user(Enams.RoleEnum.ADMIN)
    service = WorkflowServiceStub()
    task_id = uuid4()

    with make_client(admin, service) as client:
        approve_response = client.post(f"/task/approve/{task_id}")
        assert approve_response.status_code == 200
        assert service.call == ("approve_task", (task_id, admin))

        return_response = client.post(
            f"/task/return/{task_id}",
            json={"content": "  Please correct this.  "},
        )
        assert return_response.status_code == 200
        assert service.call == (
            "return_task",
            (task_id, admin, "Please correct this."),
        )


def test_workflow_routes_reject_wrong_roles():
    viewer = make_user(Enams.RoleEnum.VIEWER)
    service = WorkflowServiceStub()

    with make_client(viewer, service) as client:
        assert client.post(f"/task/submit/{uuid4()}").status_code == 403
        assert client.post(f"/task/approve/{uuid4()}").status_code == 403


def test_return_route_requires_nonblank_comment():
    admin = make_user(Enams.RoleEnum.ADMIN)
    service = WorkflowServiceStub()

    with make_client(admin, service) as client:
        response = client.post(
            f"/task/return/{uuid4()}",
            json={"content": "   "},
        )

    assert response.status_code == 422


def test_new_task_routes_are_available_alongside_old_routes():
    developer = make_user(Enams.RoleEnum.DEVELOPER)
    admin = make_user(Enams.RoleEnum.ADMIN)
    service = WorkflowServiceStub()
    task_id = uuid4()

    with make_client(developer, service) as client:
        assert client.post(f"/task/{task_id}/submit").status_code == 200
        assert client.post(f"/task/submit/{task_id}").status_code == 200

    with make_client(admin, service) as client:
        assert client.post(f"/task/{task_id}/approve").status_code == 200
        assert client.post(f"/task/approve/{task_id}").status_code == 200
