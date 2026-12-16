from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from server.Models.user import UserAlreadyExists, UserInUse, UserNotFound


async def handle_user_not_found(
    _request: Request,
    _exc: UserNotFound,
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": "User not found"},
    )


async def handle_user_already_exists(
    _request: Request,
    _exc: UserAlreadyExists,
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": "A user with this username already exists"},
    )


async def handle_user_in_use(
    _request: Request,
    _exc: UserInUse,
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": "Cannot delete a user that is referenced by other records"},
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(UserNotFound, handle_user_not_found)
    app.add_exception_handler(UserAlreadyExists, handle_user_already_exists)
    app.add_exception_handler(UserInUse, handle_user_in_use)
