from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class CommentIn(BaseModel):
    content: str
    task_id: UUID
    user_id: UUID


class CommentOut(BaseModel):
    id: UUID
    content: str
    task_id: UUID
    user_id: UUID
    created_at: datetime