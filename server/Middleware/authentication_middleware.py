from uuid import UUID

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from starlette.middleware.base import RequestResponseEndpoint

from server.Auth.jwt_utils import decode_access_token
from server.Models.Enams import RoleEnum


PUBLIC_ROUTES = {
    ("POST", "/auth/login"),
    ("POST", "/auth/logout"),
    ("GET", "/docs"),
    ("GET", "/openapi.json"),
    ("GET", "/redoc"),
    ("GET", "/docs/oauth2-redirect"),
}


def register_authentication_middleware(app: FastAPI) -> None:
    @app.middleware("http")
    async def authentication_middleware(
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        if (request.method, request.url.path) in PUBLIC_ROUTES:
            return await call_next(request)

        token = request.cookies.get("access_token")
        if not token:
            return JSONResponse(
                status_code=401,
                content={"detail": "Not authenticated"},
            )

        try:
            payload = decode_access_token(token)
            user_id = UUID(payload["sub"])
            role = RoleEnum(payload["role"])
        except (ValueError, KeyError, TypeError):
            return JSONResponse(
                status_code=401,
                content={"detail": "Invalid or expired token"},
            )

        request.state.user_id = user_id
        request.state.user_role = role
        return await call_next(request)