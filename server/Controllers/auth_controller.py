from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from server.Auth.auth_dependencies import get_current_user
from server.Auth.auth_service import AuthService, InvalidCredentials
from server.DB.database import get_session
from server.Models.user import User
from server.Repositories.user_repository import User_Repository
from server.Schemas.auth_schemas import LoginIn
from server.Schemas.user_schemas import UserOut
from server.config import COOKIE_SECURE


def auth_router() -> APIRouter:
    router = APIRouter(prefix="/auth", tags=["Authentication"])

    @router.post("/login")
    def login(
        login: LoginIn,
        session: Session = Depends(get_session),
    ) -> JSONResponse:
        try:
            user, token = AuthService(User_Repository(session)).login(login)
        except InvalidCredentials:
            raise HTTPException(
                status_code=401,
                detail="Invalid username or password",
            )

        response = JSONResponse(
            content=UserOut(
                id=user.id,
                username=user.username,
                role=user.role,
                name=user.name,
                phone=user.phone,
            ).model_dump(mode="json")
        )
        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            samesite="strict",
            secure=COOKIE_SECURE,
            max_age=60 * 60,
        )
        return response

    @router.post("/logout")
    def logout() -> JSONResponse:
        response = JSONResponse(content={"detail": "Logged out"})
        response.delete_cookie(
            key="access_token",
            httponly=True,
            samesite="strict",
            secure=COOKIE_SECURE,
        )
        return response

    @router.get("/me", response_model=UserOut)
    def me(current_user: User = Depends(get_current_user)) -> UserOut:
        return UserOut(
            id=current_user.id,
            username=current_user.username,
            role=current_user.role,
            name=current_user.name,
            phone=current_user.phone,
        )

    return router