from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID

from server.Models import Enams


@dataclass
class Task:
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
