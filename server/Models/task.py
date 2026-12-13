from dataclasses import Field
from datetime import datetime

from pydantic import BaseModel

from server.Models.Enams import StatusEnum, PriorityEnum


class Task(BaseModel):
    id: int
    project: int
    title: str
    description: str
    priority: PriorityEnum
    status: StatusEnum
    created_at: datetime = Field(default_factory=datetime.now)
    due_date: datetime
    completed_at: datetime
    developer: int



