from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, field_validator


class CommentIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    content: str

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, value: str) -> str:
        content = value.strip()
        if not content:
            raise ValueError("Comment content cannot be blank")
        return content


class CommentOut(BaseModel):
    id: UUID
    content: str
    task_id: UUID
    user_id: UUID
    created_at: datetime