from datetime import datetime


@dataclass
class Comment:
    id: UUID
    content: str
    task_id: UUID
    user_id: UUID
    created_at: datetime
