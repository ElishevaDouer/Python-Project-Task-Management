from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from server.Models.project import (
    ProjectAlreadyExists,
    ProjectInUse,
    ProjectNotFound,
)
from server.Models.user import UserAlreadyExists, UserInUse, UserNotFound


async def handle_project_not_found(
    _request: Request,
    _exc: ProjectNotFound,
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": "Project not found"})


async def handle_project_already_exists(
    _request: Request,
    _exc: ProjectAlreadyExists,
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": "A project with this name already exists"},
    )


async def handle_project_in_use(
    _request: Request,
    _exc: ProjectInUse,
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": "Cannot delete a project that has tasks"},
    )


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
    app.add_exception_handler(ProjectNotFound, handle_project_not_found)
    app.add_exception_handler(ProjectAlreadyExists, handle_project_already_exists)
    app.add_exception_handler(ProjectInUse, handle_project_in_use)
