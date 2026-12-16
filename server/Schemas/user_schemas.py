from uuid import UUID

from pydantic import BaseModel
from server.Models import Enams


class UserIn (BaseModel):
    username: str
    password: str
    role: Enams.RoleEnum
    name: str
    phone: str



class UserOut (BaseModel):
    id:UUID
    username: str
    role: Enams.RoleEnum
    name: str
    phone: str