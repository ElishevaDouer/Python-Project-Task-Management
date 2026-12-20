from datetime import datetime, timedelta
from uuid import uuid4

import pytest

from server.Models import Enams
from server.Models.comment import Comment, CommentForbidden
from server.Models.task import Task, TaskNotFound
from server.Models.user import User
from server.Schemas.comment_schema import CommentIn, CommentOut
from server.Services.comment_service import Comment_Service


class CommentRepositoryStub:
    def __init__(self):
        self.comments = []

    def get_comments_by_task(self, task_id):
        return [
            comment for comment in self.comments
            if comment.task_id == task_id
        ]

    def add_comment(self, comment):
        self.comments.append(comment)
        return comment


class TaskRepositoryStub:
    def __init__(self, tasks):
        self.tasks = {task.id: task for task in tasks}

    def get_task(self, task_id):
        return self.tasks.get(task_id)


def make_user(role, user_id=None):
    return User(
        id=user_id or uuid4(),
        username=f"comment-{role.value}-{uuid4()}",
        password="hashed",
        role=role,
        name="Comment Test User",
        phone="",
    )


def make_task(developer_id=None):
    now = datetime.now()
    return Task(
        id=uuid4(),
        project_id=uuid4(),
        title="Comment task",
        description="Task for comment service tests",
        priority=Enams.PriorityEnum.MEDIUM,
        status=Enams.StatusEnum.OPEN,
        created_at=now,
        due_date=now + timedelta(days=1),
        developer_id=developer_id,
    )


def make_service(task):
    comment_repository = CommentRepositoryStub()
    task_repository = TaskRepositoryStub([task])
    return (
        Comment_Service(comment_repository, task_repository),
        comment_repository,
    )


def test_admin_can_add_comment_with_authenticated_identity():
    admin = make_user(Enams.RoleEnum.ADMIN)
    task = make_task()
    service, repository = make_service(task)

    result = service.add_comment(
        task.id,
        CommentIn(content="Admin note"),
        admin,
    )

    assert isinstance(result, CommentOut)
    assert result.task_id == task.id
    assert result.user_id == admin.id
    assert repository.comments[0].user_id == admin.id


def test_assigned_developer_can_add_comment():
    developer = make_user(Enams.RoleEnum.DEVELOPER)
    task = make_task(developer.id)
    service, _repository = make_service(task)

    result = service.add_comment(
        task.id,
        CommentIn(content="Developer note"),
        developer,
    )

    assert result.user_id == developer.id


@pytest.mark.parametrize("role", [Enams.RoleEnum.VIEWER, Enams.RoleEnum.DEVELOPER])
def test_unauthorized_user_cannot_add_comment(role):
    assigned_developer = make_user(Enams.RoleEnum.DEVELOPER)
    user = make_user(role)
    task = make_task(assigned_developer.id)
    service, repository = make_service(task)

    with pytest.raises(CommentForbidden):
        service.add_comment(task.id, CommentIn(content="Not allowed"), user)

    assert repository.comments == []


def test_add_comment_requires_existing_task():
    user = make_user(Enams.RoleEnum.ADMIN)
    service, _repository = make_service(make_task())

    with pytest.raises(TaskNotFound):
        service.add_comment(uuid4(), CommentIn(content="Comment"), user)


def test_get_comments_applies_task_visibility():
    developer = make_user(Enams.RoleEnum.DEVELOPER)
    task = make_task()
    service, repository = make_service(task)
    repository.comments.append(
        Comment(
            id=uuid4(),
            content="Existing note",
            task_id=task.id,
            user_id=make_user(Enams.RoleEnum.ADMIN).id,
            created_at=datetime.now(),
        )
    )

    assert len(service.get_comments_by_task(task.id, developer)) == 1

    another_developer = make_user(Enams.RoleEnum.DEVELOPER)
    task.status = Enams.StatusEnum.IN_PROGRESS
    with pytest.raises(CommentForbidden):
        service.get_comments_by_task(task.id, another_developer)


def test_viewer_cannot_view_comments_even_when_task_is_visible():
    viewer = make_user(Enams.RoleEnum.VIEWER)
    task = make_task()
    service, _repository = make_service(task)

    with pytest.raises(CommentForbidden):
        service.get_comments_by_task(task.id, viewer)
