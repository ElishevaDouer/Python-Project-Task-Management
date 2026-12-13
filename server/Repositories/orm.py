from uuid import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from server.Models import Enams


class Base(DeclarativeBase): ...

class UserRow(Base):
    __tablename__ = "users"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    password: Mapped[str]
    role: Mapped[Enams.RoleEnum]
    name: Mapped[str]
    phone: Mapped[str]
