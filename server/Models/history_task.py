from datetime import datetime


@dataclass
class HistoryTask:
    id: UUID
    task_id: UUID
    user_id: UUID
    field: Enams.FieldsEnum
    old_value: str
    new_value: str
    created_at: datetime