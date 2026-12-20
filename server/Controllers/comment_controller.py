from uuid import UUID

from fastapi import APIRouter, Depends

from server.Auth.auth_dependencies import get_current_user
from server.DB.dependencies import get_comment_service
from server.Models.user import User
from server.Schemas.comment_schema import CommentIn, CommentOut
from server.Services.comment_service import Comment_Service


def comment_router() -> APIRouter:
    router = APIRouter(tags=["Comments"])

    @router.get(
        "/task/{task_id}/comments",
        response_model=list[CommentOut],
    )
    def get_task_comments(
        task_id: UUID,
        current_user: User = Depends(get_current_user),
        service: Comment_Service = Depends(get_comment_service),
    ) -> list[CommentOut]:
        return service.get_comments_by_task(task_id, current_user)

    @router.post(
        "/task/{task_id}/comments",
        response_model=CommentOut,
        status_code=201,
    )
    def add_task_comment(
        task_id: UUID,
        comment_in: CommentIn,
        current_user: User = Depends(get_current_user),
        service: Comment_Service = Depends(get_comment_service),
    ) -> CommentOut:
        return service.add_comment(task_id, comment_in, current_user)

    return router
