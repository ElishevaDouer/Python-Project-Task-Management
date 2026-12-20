from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from server.Models import Enams


class HistoryTaskForbidden(Exception):
    def __init__(self, task_id: UUID):
        self.task_id = task_id


@dataclass
class HistoryTask:
    id: UUID
    task_id: UUID
    user_id: UUID
    field: Enams.FieldsEnum
    old_value: str
    new_value: str
    created_at: datetime
    user_name: str | None = field(default=None, compare=False)
    old_display_value: str | None = field(default=None, compare=False)
    new_display_value: str | None = field(default=None, compare=False)