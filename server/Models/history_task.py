from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from server.Models import Enams


@dataclass
class HistoryTask:
    id: UUID
    task_id: UUID
    user_id: UUID
    field: Enams.FieldsEnum
    old_value: str
    new_value: str
    created_at: datetime