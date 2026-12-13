from datetime import datetime
from dataclasses import Field

from pydantic import BaseModel


class Project(BaseModel):
    id: int
    project_name: str = Field(min_length=3)
    description: str = Field(min_length=10, max_length=2000)
    created_at: datetime = Field(default_factory=datetime.now)
    admin: int