from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ProjectIn(BaseModel):
    project_name: str
    description: str


class ProjectUpdate(BaseModel):
    project_name: str | None = None
    description: str | None = None


class ProjectOut(BaseModel):
    id: UUID
    project_name: str
    description: str
    created_at: datetime
    admin_id: UUID
    admin_name: str | None = None