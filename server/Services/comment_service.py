from uuid import UUID

from server.Models.Enams import RoleEnum
from server.Models.comment import CommentForbidden
from server.Models.task import Task, TaskNotFound
from server.Models.user import User
from server.Repositories.interfaces.interface_comment_repository import (
    I_Comment_Repository,
)
from server.Repositories.interfaces.interface_task_repository import I_Task_Repository
from server.Schemas.comment_schema import CommentIn, CommentOut
from server.Services.Map.Comment_Map import (
    Comment_in_to_Comment,
    Comment_to_Comment_out,
)


class Comment_Service:
    def __init__(
        self,
        comment_repository: I_Comment_Repository,
        task_repository: I_Task_Repository,
    ):
        self.comment_repository = comment_repository
        self.task_repository = task_repository

    def get_comments_by_task(
        self,
        task_id: UUID,
        current_user: User,
    ) -> list[CommentOut]:
        task = self._get_task(task_id)
        if not self._can_view_comments(task, current_user):
            raise CommentForbidden(task_id)
        comments = self.comment_repository.get_comments_by_task(task_id)
        return [Comment_to_Comment_out(comment) for comment in comments]

    def add_comment(
        self,
        task_id: UUID,
        comment_in: CommentIn,
        current_user: User,
    ) -> CommentOut:
        task = self._get_task(task_id)
        if not self._can_add_comment(task, current_user):
            raise CommentForbidden(task_id)

        comment = Comment_in_to_Comment(
            comment_in,
            task_id=task_id,
            user_id=current_user.id,
        )
        created = self.comment_repository.add_comment(comment)
        return Comment_to_Comment_out(created)

    def _get_task(self, task_id: UUID) -> Task:
        task = self.task_repository.get_task(task_id)
        if task is None:
            raise TaskNotFound(task_id)
        return task

    @staticmethod
    def _can_add_comment(task: Task, user: User) -> bool:
        return user.role == RoleEnum.ADMIN or (
            user.role == RoleEnum.DEVELOPER
            and task.developer_id == user.id
        )

    @staticmethod
    def _can_view_comments(task: Task, user: User) -> bool:
        if user.role == RoleEnum.ADMIN:
            return True
        return user.role == RoleEnum.DEVELOPER and (
            task.developer_id == user.id
            or (
                task.developer_id is None
                and task.status.value == "open"
            )
        )
