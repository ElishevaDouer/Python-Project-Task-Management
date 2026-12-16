from datetime import datetime
from uuid import uuid4

from server.Models.comment import Comment
from server.Models.history_task import HistoryTask
from server.Models.project import Project
from server.Models.task import Task
from server.Models.user import User
from server.Repositories.orm import (
    CommentRow,
    HistoryTasksRow,
    ProjectRow,
    TaskRow,
    UserRow,
)
from server.Schemas.comment_schema import CommentIn, CommentOut
from server.Schemas.history_task_schema import HistoryTaskOut, HistoryTaskIn
from server.Schemas.project_schema import ProjectIn, ProjectOut
from server.Schemas.task_schema import TaskIn, TaskOut
from server.Schemas.user_schemas import UserIn, UserOut


# # ================= User =================
# def user_in_to_entity(data: UserIn, hashed_password: str) -> User:
#     return User(
#         id=uuid4(),
#         username=data.username,
#         password=hashed_password,
#         role=data.role,
#         name=data.name,
#         phone=data.phone,
#     )
#
#
# def user_row_to_entity(row: UserRow) -> User:
#     return User(
#         id=row.id,
#         username=row.username,
#         password=row.password,
#         role=row.role,
#         name=row.name,
#         phone=row.phone,
#     )
#
#
# def user_entity_to_row(entity: User) -> UserRow:
#     return UserRow(
#         id=entity.id,
#         username=entity.username,
#         password=entity.password,
#         role=entity.role,
#         name=entity.name,
#         phone=entity.phone,
#     )
#
#
# def user_entity_to_out(entity: User) -> UserOut:
#     return UserOut(
#         id=entity.id,
#         username=entity.username,
#         role=entity.role,
#         name=entity.name,
#         phone=entity.phone,
#     )
#


# ================= Project =================
def project_in_to_entity(data: ProjectIn) -> Project:
    return Project(
        id=uuid4(),
        project_name=data.project_name,
        description=data.description,
        created_at=datetime.now(),
        admin_id=data.admin_id,
    )


def project_row_to_entity(row: ProjectRow) -> Project:
    return Project(
        id=row.id,
        project_name=row.project_name,
        description=row.description,
        created_at=row.created_at,
        admin_id=row.admin_id,
    )


def project_entity_to_row(entity: Project) -> ProjectRow:
    return ProjectRow(
        id=entity.id,
        project_name=entity.project_name,
        description=entity.description,
        created_at=entity.created_at,
        admin_id=entity.admin_id,
    )


def project_entity_to_out(entity: Project) -> ProjectOut:
    return ProjectOut(
        id=entity.id,
        project_name=entity.project_name,
        description=entity.description,
        created_at=entity.created_at,
        admin_id=entity.admin_id,
    )


# ================= Task =================
def task_in_to_entity(data: TaskIn) -> Task:
    return Task(
        id=uuid4(),
        project_id=data.project_id,
        title=data.title,
        description=data.description,
        priority=data.priority,
        status=data.status,
        created_at=datetime.now(),
        due_date=data.due_date,
        completed_at=None,
        developer_id=data.developer_id,
    )


def task_row_to_entity(row: TaskRow) -> Task:
    return Task(
        id=row.id,
        project_id=row.project_id,
        title=row.title,
        description=row.description,
        priority=row.priority,
        status=row.status,
        created_at=row.created_at,
        due_date=row.due_date,
        completed_at=row.completed_at,
        developer_id=row.developer_id,
    )


def task_entity_to_row(entity: Task) -> TaskRow:
    return TaskRow(
        id=entity.id,
        project_id=entity.project_id,
        title=entity.title,
        description=entity.description,
        priority=entity.priority,
        status=entity.status,
        created_at=entity.created_at,
        due_date=entity.due_date,
        completed_at=entity.completed_at,
        developer_id=entity.developer_id,
    )


def task_entity_to_out(entity: Task) -> TaskOut:
    return TaskOut(
        id=entity.id,
        project_id=entity.project_id,
        title=entity.title,
        description=entity.description,
        priority=entity.priority,
        status=entity.status,
        created_at=entity.created_at,
        due_date=entity.due_date,
        completed_at=entity.completed_at,
        developer_id=entity.developer_id,
    )


# ================= Comment =================
def comment_in_to_entity(data: CommentIn) -> Comment:
    return Comment(
        id=uuid4(),
        content=data.content,
        task_id=data.task_id,
        user_id=data.user_id,
        created_at=datetime.now(),
    )


def comment_row_to_entity(row: CommentRow) -> Comment:
    return Comment(
        id=row.id,
        content=row.content,
        task_id=row.task_id,
        user_id=row.user_id,
        created_at=row.created_at,
    )


def comment_entity_to_row(entity: Comment) -> CommentRow:
    return CommentRow(
        id=entity.id,
        content=entity.content,
        task_id=entity.task_id,
        user_id=entity.user_id,
        created_at=entity.created_at,
    )


def comment_entity_to_out(entity: Comment) -> CommentOut:
    return CommentOut(
        id=entity.id,
        content=entity.content,
        task_id=entity.task_id,
        user_id=entity.user_id,
        created_at=entity.created_at,
    )


# ================= HistoryTask =================
def history_in_to_entity(data: HistoryTaskIn) -> HistoryTask:
    return HistoryTask(
        id=uuid4(),
        task_id=data.task_id,
        user_id=data.user_id,
        field=data.field,
        old_value=data.old_value,
        new_value=data.new_value,
        created_at=datetime.now(),
    )


def history_row_to_entity(row: HistoryTasksRow) -> HistoryTask:
    return HistoryTask(
        id=row.id,
        task_id=row.task_id,
        user_id=row.user_id,
        field=row.field,
        old_value=row.old_value,
        new_value=row.new_value,
        created_at=row.created_at,
    )


def history_entity_to_row(entity: HistoryTask) -> HistoryTasksRow:
    return HistoryTasksRow(
        id=entity.id,
        task_id=entity.task_id,
        user_id=entity.user_id,
        field=entity.field,
        old_value=entity.old_value,
        new_value=entity.new_value,
        created_at=entity.created_at,
    )


def history_entity_to_out(entity: HistoryTask) -> HistoryTaskOut:
    return HistoryTaskOut(
        id=entity.id,
        task_id=entity.task_id,
        user_id=entity.user_id,
        field=entity.field,
        old_value=entity.old_value,
        new_value=entity.new_value,
        created_at=entity.created_at,
    )
