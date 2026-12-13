from uuid import UUID

from pydantic import BaseModel
from server.Models import Enams


class User_in (BaseModel):
    username: str
    password: str
    role: Enams.RoleEnum
    name: str
    phone: str



class User_out (BaseModel):
    id:UUID
    username: str
    role: Enams.RoleEnum
    name: str
    phone: str