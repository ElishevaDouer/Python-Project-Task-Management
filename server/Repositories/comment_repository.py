from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from server.Models.comment import Comment
from server.Repositories.interfaces.interface_comment_repository import (
    I_Comment_Repository,
)
from server.Repositories.orm import CommentRow
from server.Services.Map.Comment_Map import (
    Comment_row_to_Comment,
    Comment_to_Comment_row,
)


class Comment_Repository(I_Comment_Repository):
    def __init__(self, session: Session):
        self.session = session

    def get_comments_by_task(self, task_id: UUID) -> list[Comment]:
        rows = self.session.scalars(
            select(CommentRow)
            .where(CommentRow.task_id == task_id)
            .order_by(CommentRow.created_at, CommentRow.id)
        ).all()
        return [Comment_row_to_Comment(row) for row in rows]

    def add_comment(self, comment: Comment) -> Comment:
        self.session.add(Comment_to_Comment_row(comment))
        try:
            self.session.commit()
        except IntegrityError:
            self.session.rollback()
            raise
        return comment
