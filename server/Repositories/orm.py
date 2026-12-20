from datetime import datetime
from uuid import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import DateTime, ForeignKey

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
    projects: Mapped[list["ProjectRow"]] = relationship(back_populates="admin")
    assigned_tasks: Mapped[list["TaskRow"]] = relationship(back_populates="developer")


class ProjectRow(Base):
    __tablename__ = "projects"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    project_name: Mapped[str] = mapped_column(unique=True)
    description: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(DateTime)
    admin_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    admin: Mapped["UserRow"] = relationship(back_populates="projects")
    tasks: Mapped[list["TaskRow"]] = relationship(back_populates="project")


class TaskRow(Base):
    __tablename__ = "tasks"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"))
    title: Mapped[str]
    description: Mapped[str]
    priority: Mapped[str]
    status: Mapped[Enams.StatusEnum]
    created_at: Mapped[datetime] = mapped_column(DateTime)
    due_date: Mapped[datetime] = mapped_column(DateTime)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    developer_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    project: Mapped["ProjectRow"] = relationship(back_populates="tasks")
    developer: Mapped["UserRow | None"] = relationship(back_populates="assigned_tasks")


class CommentRow(Base):
    __tablename__ = "comments"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    content: Mapped[str]
    task_id: Mapped[UUID] = mapped_column(ForeignKey("tasks.id"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime)


class HistoryTasksRow(Base):
    __tablename__ = "history_tasks"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    task_id: Mapped[UUID] = mapped_column(ForeignKey("tasks.id"))
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    field: Mapped[Enams.FieldsEnum]
    old_value: Mapped[str]
    new_value: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(DateTime)
