from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from server.Models import Enams

class HistoryTaskIn(BaseModel):
    task_id: UUID
    user_id: UUID
    field: Enams.FieldsEnum
    old_value: str
    new_value: str


class HistoryTaskOut(BaseModel):
    id: UUID
    task_id: UUID
    user_id: UUID
    field: Enams.FieldsEnum
    old_value: str
    new_value: str
    created_at: datetime
    user_name: str | None = None
    old_display_value: str | None = None
    new_display_value: str | None = None