from sqlalchemy.orm import Session
from fastapi import Depends

from server.DB.database import get_session
from server.Repositories.user_repository import User_Repository
from server.Services.user_service import User_Service


def get_user_service(session: Session = Depends(get_session)) -> User_Service:
    repository = User_Repository(session)
    return User_Service(repository)