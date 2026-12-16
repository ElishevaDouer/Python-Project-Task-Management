from datetime import datetime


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

