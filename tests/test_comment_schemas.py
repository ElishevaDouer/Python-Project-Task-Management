import pytest
from pydantic import ValidationError

from server.Schemas.comment_schema import CommentIn, CommentOut


def test_comment_input_trims_valid_content():
    comment = CommentIn(content="  Please review this task.  ")

    assert comment.content == "Please review this task."


@pytest.mark.parametrize("content", ["", " ", " \n\t "])
def test_comment_input_rejects_blank_content(content):
    with pytest.raises(ValidationError):
        CommentIn(content=content)


@pytest.mark.parametrize("extra", ["task_id", "user_id"])
def test_comment_input_rejects_task_and_author_ids(extra):
    with pytest.raises(ValidationError):
        CommentIn(content="A comment", **{extra: "4f94a87a-b102-4eb6-84c1-f39e470e8a73"})


def test_comment_output_contains_task_author_and_creation_time():
    from datetime import datetime
    from uuid import uuid4

    now = datetime.now()
    comment = CommentOut(
        id=uuid4(),
        content="A comment",
        task_id=uuid4(),
        user_id=uuid4(),
        created_at=now,
    )

    assert comment.user_id is not None
    assert comment.task_id is not None
    assert comment.created_at == now
