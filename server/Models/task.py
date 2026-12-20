from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID

from server.Models import Enams


class TaskError(Exception): ...
class TaskNotFound(TaskError):
    def __init__(self, task_id: UUID):
        self.task_id = task_id


class TaskInUse(TaskError):
    def __init__(self, task_id: UUID):
        self.task_id = task_id


class TaskNotClaimable(TaskError):
    def __init__(self, task_id: UUID):
        self.task_id = task_id


class TaskClaimForbidden(TaskError): ...


class TaskActionForbidden(TaskError): ...


class TaskInvalidTransition(TaskError):
    def __init__(self, task_id: UUID):
        self.task_id = task_id


class TaskAssignmentImmutable(TaskError):
    def __init__(self, task_id: UUID):
        self.task_id = task_id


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
    completed_at: Optional[datetime] = None
    developer_id: Optional[UUID] = None
    developer_name: Optional[str] = field(default=None, compare=False)
