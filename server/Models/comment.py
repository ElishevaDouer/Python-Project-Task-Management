from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class Comment:
    id: UUID
    content: str
    task_id: UUID
    user_id: UUID
    created_at: datetime
