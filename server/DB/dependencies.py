from sqlalchemy.orm import Session
from fastapi import Depends

from server.DB.database import get_session
from server.Repositories.project_repository import Project_Repository
from server.Repositories.task_repository import Task_Repository
from server.Repositories.user_repository import User_Repository
from server.Repositories.comment_repository import Comment_Repository
from server.Repositories.history_task_repository import HistoryTask_Repository
from server.Services.comment_service import Comment_Service
from server.Services.history_task_service import HistoryTask_Service
from server.Services.project_service import Project_Service
from server.Services.task_service import Task_Service
from server.Services.user_service import User_Service


def get_user_service(session: Session = Depends(get_session)) -> User_Service:
    repository = User_Repository(session)
    return User_Service(repository)


def get_project_service(session: Session = Depends(get_session)) -> Project_Service:
    repository = Project_Repository(session)
    return Project_Service(repository)


def get_task_service(session: Session = Depends(get_session)) -> Task_Service:
    repository = Task_Repository(session)
    return Task_Service(repository)


def get_comment_service(
    session: Session = Depends(get_session),
) -> Comment_Service:
    comment_repository = Comment_Repository(session)
    task_repository = Task_Repository(session)
    return Comment_Service(comment_repository, task_repository)


def get_history_task_service(
    session: Session = Depends(get_session),
) -> HistoryTask_Service:
    history_repository = HistoryTask_Repository(session)
    task_repository = Task_Repository(session)
    return HistoryTask_Service(history_repository, task_repository)