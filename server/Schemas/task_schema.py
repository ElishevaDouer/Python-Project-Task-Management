from datetime import datetime
from uuid import UUID
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator

from server.Models import Enams


class TaskIn(BaseModel):
    project_id: UUID
    title: str
    description: str
    priority: str
    due_date: datetime
    developer_id: Optional[UUID] = None


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Optional[str] = None
    description: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None


class TaskReturnIn(BaseModel):
    content: str

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, value: str) -> str:
        content = value.strip()
        if not content:
            raise ValueError("Return comment cannot be blank")
        return content


class TaskOut(BaseModel):
    id: UUID
    project_id: UUID
    title: str
    description: str
    priority: str
    status: Enams.StatusEnum
    created_at: datetime
    due_date: datetime
    completed_at: Optional[datetime] = None
    developer_id: Optional[UUID] = None
    developer_name: Optional[str] = None