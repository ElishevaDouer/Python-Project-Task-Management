from datetime import datetime, timedelta
from uuid import uuid4

from server.Models import Enams
from server.Models.comment import Comment
from server.Repositories.comment_repository import Comment_Repository
from server.Repositories.orm import ProjectRow, TaskRow, UserRow


def create_task_context(db_session):
    now = datetime.now()
    admin = UserRow(
        id=uuid4(),
        username=f"comment-admin-{uuid4()}",
        password="hashed",
        role=Enams.RoleEnum.ADMIN,
        name="Comment Admin",
        phone="",
    )
    db_session.add(admin)
    db_session.flush()
    project = ProjectRow(
        id=uuid4(),
        project_name=f"Comment project {uuid4()}",
        description="Comment repository test",
        created_at=now,
        admin_id=admin.id,
    )
    db_session.add(project)
    db_session.flush()
    task = TaskRow(
        id=uuid4(),
        project_id=project.id,
        title="Comment task",
        description="Comment repository test task",
        priority=Enams.PriorityEnum.MEDIUM,
        status=Enams.StatusEnum.OPEN,
        created_at=now,
        due_date=now + timedelta(days=1),
        completed_at=None,
        developer_id=None,
    )
    db_session.add(task)
    db_session.commit()
    return admin, task


def test_add_comment_persists_and_returns_comment(db_session):
    user, task = create_task_context(db_session)
    repository = Comment_Repository(db_session)
    comment = Comment(
        id=uuid4(),
        content="A useful update",
        task_id=task.id,
        user_id=user.id,
        created_at=datetime.now(),
    )

    saved = repository.add_comment(comment)

    assert saved == comment
    assert repository.get_comments_by_task(task.id) == [comment]


def test_comments_are_ordered_by_creation_time_then_id(db_session):
    user, task = create_task_context(db_session)
    repository = Comment_Repository(db_session)
    created_at = datetime.now()
    later = Comment(
        id=uuid4(),
        content="Later",
        task_id=task.id,
        user_id=user.id,
        created_at=created_at + timedelta(seconds=1),
    )
    same_time_second = Comment(
        id=uuid4(),
        content="Same timestamp, second by id",
        task_id=task.id,
        user_id=user.id,
        created_at=created_at,
    )
    same_time_first = Comment(
        id=uuid4(),
        content="Same timestamp, first by id",
        task_id=task.id,
        user_id=user.id,
        created_at=created_at,
    )

    for comment in (later, same_time_second, same_time_first):
        repository.add_comment(comment)

    expected = sorted(
        [same_time_first, same_time_second, later],
        key=lambda comment: (comment.created_at, comment.id.hex),
    )
    assert repository.get_comments_by_task(task.id) == expected


def test_comments_query_for_task_returns_empty_list_when_none_exist(db_session):
    _user, task = create_task_context(db_session)
    repository = Comment_Repository(db_session)

    assert repository.get_comments_by_task(task.id) == []
