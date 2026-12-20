from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


class CommentForbidden(Exception):
    def __init__(self, task_id: UUID):
        self.task_id = task_id


@dataclass
class Comment:
    id: UUID
    content: str
    task_id: UUID
    user_id: UUID
    created_at: datetime
