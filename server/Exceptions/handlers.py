from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from server.Models.project import (
    ProjectAlreadyExists,
    ProjectInUse,
    ProjectNotFound,
)
from server.Models.comment import CommentForbidden
from server.Models.history_task import HistoryTaskForbidden
from server.Models.task import (
    TaskActionForbidden,
    TaskAssignmentImmutable,
    TaskClaimForbidden,
    TaskInUse,
    TaskInvalidTransition,
    TaskNotClaimable,
    TaskNotFound,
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


async def handle_task_not_found(
    _request: Request,
    _exc: TaskNotFound,
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": "Task not found"})


async def handle_task_in_use(
    _request: Request,
    _exc: TaskInUse,
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": "Cannot delete the task"},
    )


async def handle_task_not_claimable(
    _request: Request,
    _exc: TaskNotClaimable,
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": "Task is already assigned or is not open"},
    )


async def handle_task_claim_forbidden(
    _request: Request,
    _exc: TaskClaimForbidden,
) -> JSONResponse:
    return JSONResponse(
        status_code=403,
        content={"detail": "Only developers can claim tasks"},
    )


async def handle_task_assignment_immutable(
    _request: Request,
    _exc: TaskAssignmentImmutable,
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": "Task assignment cannot be changed"},
    )


async def handle_task_action_forbidden(
    _request: Request,
    _exc: TaskActionForbidden,
) -> JSONResponse:
    return JSONResponse(status_code=403, content={"detail": "Task action forbidden"})


async def handle_task_invalid_transition(
    _request: Request,
    _exc: TaskInvalidTransition,
) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": "Task status changed or does not allow this action"},
    )


async def handle_comment_forbidden(
    _request: Request,
    _exc: CommentForbidden,
) -> JSONResponse:
    return JSONResponse(
        status_code=403,
        content={"detail": "Comment action forbidden"},
    )


async def handle_history_task_forbidden(
    _request: Request,
    _exc: HistoryTaskForbidden,
) -> JSONResponse:
    return JSONResponse(
        status_code=403,
        content={"detail": "History action forbidden"},
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(UserNotFound, handle_user_not_found)
    app.add_exception_handler(UserAlreadyExists, handle_user_already_exists)
    app.add_exception_handler(UserInUse, handle_user_in_use)
    app.add_exception_handler(ProjectNotFound, handle_project_not_found)
    app.add_exception_handler(ProjectAlreadyExists, handle_project_already_exists)
    app.add_exception_handler(ProjectInUse, handle_project_in_use)
    app.add_exception_handler(TaskNotFound, handle_task_not_found)
    app.add_exception_handler(TaskInUse, handle_task_in_use)
    app.add_exception_handler(TaskNotClaimable, handle_task_not_claimable)
    app.add_exception_handler(TaskClaimForbidden, handle_task_claim_forbidden)
    app.add_exception_handler(
        TaskAssignmentImmutable,
        handle_task_assignment_immutable,
    )
    app.add_exception_handler(TaskActionForbidden, handle_task_action_forbidden)
    app.add_exception_handler(TaskInvalidTransition, handle_task_invalid_transition)
    app.add_exception_handler(CommentForbidden, handle_comment_forbidden)
    app.add_exception_handler(
        HistoryTaskForbidden,
        handle_history_task_forbidden,
    )
