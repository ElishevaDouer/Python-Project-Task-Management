from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4


class ProjectError(Exception): ...
class ProjectNotFound(ProjectError): ...
class ProjectAlreadyExists(ProjectError): ...
class ProjectInUse(ProjectError): ...


@dataclass
class Project:
    project_name: str
    description: str
    admin_id: UUID
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=datetime.now)
    admin_name: str | None = field(default=None, compare=False)