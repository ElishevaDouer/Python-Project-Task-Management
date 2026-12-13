from dataclasses import Field
from datetime import datetime

from pydantic import BaseModel

class Comment(BaseModel):
    id:int
    content:str
    task:int
    writer:int
    created_at: datetime = Field(default_factory=datetime.now)
