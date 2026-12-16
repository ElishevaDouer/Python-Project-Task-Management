from datetime import datetime

@dataclass
class Project:
    id: UUID
    project_name: str
    description: str
    created_at: datetime
    admin_id: UUID