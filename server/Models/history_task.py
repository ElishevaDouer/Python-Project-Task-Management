from dataclasses import Field
from datetime import datetime

from pydantic import BaseModel

from server.Models.Enams import FieldsEnum


class History_task(BaseModel):
    id: int
    task: int
    user: int
    field: FieldsEnum
    old_value: str
    new_value: str