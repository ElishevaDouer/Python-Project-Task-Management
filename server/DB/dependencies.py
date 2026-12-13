from sqlalchemy.orm import Session
from fastapi import Depends

from server.DB.database import get_session
from server.Services.user_service import User_Service


def get_user_service(session: Session = Depends(get_session)) -> User_Service:
    repo = User_Service(session)     # ← Session נכנס ל-repository
    return User_Service(repo)                     # ← repository נכנס ל-service