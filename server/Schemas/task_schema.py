from datetime import datetime
from uuid import UUID
from typing import Optional

from pydantic import BaseModel

from server.Models import Enams


class TaskIn(BaseModel):
    project_id: UUID
    title: str
    description: str
    priority: str
    status: Enams.StatusEnum
    due_date: datetime
    developer_id: UUID


class TaskOut(BaseModel):
    id: UUID
    project_id: UUID
    title: str
    description: str
    priority: str
    status: Enams.StatusEnum
    created_at: datetime
    due_date: datetime
    completed_at: Optional[datetime]
    developer_id: UUID