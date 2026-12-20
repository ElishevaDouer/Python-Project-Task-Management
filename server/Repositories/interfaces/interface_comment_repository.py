from abc import ABC, abstractmethod
from uuid import UUID

from server.Models.comment import Comment


class I_Comment_Repository(ABC):
    @abstractmethod
    def get_comments_by_task(self, task_id: UUID) -> list[Comment]: ...

    @abstractmethod
    def add_comment(self, comment: Comment) -> Comment: ...
