
from dataclasses import dataclass, field
from uuid import UUID, uuid4

from server.Models import Enams

#אוביקטים של שגיאות
class UserError(Exception): ...
class UserNotFound(UserError): ...
class UserAlreadyExists(UserError): ...
class UserInUse(UserError): ...


@dataclass
class User:
    username: str
    password: str
    role: Enams.RoleEnum
    name: str
    phone: str
    id: UUID = field(default_factory=uuid4)

#ולידציות באיתחול
    # def __post_init__(self):
    #     if not self.password:
    #         raise ValueError("סיסמה היא שדה חובה")
