from datetime import datetime
from uuid import UUID, uuid4

from server.Models.comment import Comment
from server.Repositories.orm import CommentRow
from server.Schemas.comment_schema import CommentIn, CommentOut


def Comment_in_to_Comment(
    comment_in: CommentIn,
    task_id: UUID,
    user_id: UUID,
) -> Comment:
    return Comment(
        id=uuid4(),
        content=comment_in.content,
        task_id=task_id,
        user_id=user_id,
        created_at=datetime.now(),
    )


def Comment_row_to_Comment(row: CommentRow) -> Comment:
    return Comment(
        id=row.id,
        content=row.content,
        task_id=row.task_id,
        user_id=row.user_id,
        created_at=row.created_at,
    )


def Comment_to_Comment_row(comment: Comment) -> CommentRow:
    return CommentRow(
        id=comment.id,
        content=comment.content,
        task_id=comment.task_id,
        user_id=comment.user_id,
        created_at=comment.created_at,
    )


def Comment_to_Comment_out(comment: Comment) -> CommentOut:
    return CommentOut(
        id=comment.id,
        content=comment.content,
        task_id=comment.task_id,
        user_id=comment.user_id,
        created_at=comment.created_at,
    )
