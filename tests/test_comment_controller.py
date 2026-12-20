from datetime import datetime
from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from server.Auth.auth_dependencies import get_current_user
from server.Controllers.comment_controller import comment_router
from server.DB.dependencies import get_comment_service
from server.Models import Enams
from server.Models.user import User
from server.Schemas.comment_schema import CommentOut


class CommentServiceStub:
    def __init__(self):
        self.call = None

    def get_comments_by_task(self, task_id, current_user):
        self.call = ("get", task_id, current_user)
        return []

    def add_comment(self, task_id, comment_in, current_user):
        self.call = ("add", task_id, comment_in, current_user)
        return CommentOut(
            id=uuid4(),
            content=comment_in.content,
            task_id=task_id,
            user_id=current_user.id,
            created_at=datetime.now(),
        )


def make_user(role):
    return User(
        id=uuid4(),
        username=f"comment-controller-{role.value}",
        password="test-password",
        role=role,
        name="Comment Controller User",
        phone="",
    )


def make_client(user, service):
    app = FastAPI()
    app.include_router(comment_router())
    app.dependency_overrides[get_current_user] = lambda: user
    app.dependency_overrides[get_comment_service] = lambda: service
    return TestClient(app)


def test_get_task_comments_passes_authenticated_user():
    admin = make_user(Enams.RoleEnum.ADMIN)
    service = CommentServiceStub()
    task_id = uuid4()

    with make_client(admin, service) as client:
        response = client.get(f"/task/{task_id}/comments")

    assert response.status_code == 200
    assert response.json() == []
    assert service.call == ("get", task_id, admin)


def test_add_task_comment_passes_user_and_trimmed_content():
    developer = make_user(Enams.RoleEnum.DEVELOPER)
    service = CommentServiceStub()
    task_id = uuid4()

    with make_client(developer, service) as client:
        response = client.post(
            f"/task/{task_id}/comments",
            json={"content": "  Progress update  "},
        )

    assert response.status_code == 201
    assert response.json()["task_id"] == str(task_id)
    assert response.json()["user_id"] == str(developer.id)
    assert response.json()["content"] == "Progress update"
    assert service.call[0:3] == ("add", task_id, service.call[2])
    assert service.call[2].content == "Progress update"
    assert service.call[3] == developer


def test_add_task_comment_rejects_blank_content():
    admin = make_user(Enams.RoleEnum.ADMIN)
    service = CommentServiceStub()

    with make_client(admin, service) as client:
        response = client.post(
            f"/task/{uuid4()}/comments",
            json={"content": "   "},
        )

    assert response.status_code == 422
