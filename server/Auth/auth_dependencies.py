from uuid import UUID

from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from server.Auth.jwt_utils import decode_access_token
from server.DB.database import get_session
from server.Models.user import User
from server.Repositories.user_repository import User_Repository


def get_current_user(
    request: Request,
    session: Session = Depends(get_session),
) -> User:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        payload = decode_access_token(token)
        user_id = UUID(payload["sub"])
    except (ValueError, KeyError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = User_Repository(session).get_user_(user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return user