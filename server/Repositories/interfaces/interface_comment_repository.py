from abc import ABC, abstractmethod
from uuid import UUID

from server.Models.comment import Comment


class I_Comment_Repository(ABC):
    @abstractmethod
    def get_comment(self, comment_id: UUID) -> Comment | None: ...

    @abstractmethod
    def get_all_comment(self) -> list[Comment] | None: ...

    @abstractmethod
    def add_comment(self, comment: Comment) -> None: ...

    @abstractmethod
    def update_comment(self, comment: Comment) -> None: ...

    @abstractmethod
    def delete_comment(self, comment_id: UUID) -> Comment | None: ...
