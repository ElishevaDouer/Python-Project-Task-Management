from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, Response

from server.Schemas.comment_schema import CommentIn, CommentOut


def router(service: Any) -> APIRouter:
    router = APIRouter(prefix="/comment")

    @router.get("/get/{comment_id}")
    def get_comment(comment_id: UUID) -> CommentOut:
        comment = service.get_comment(comment_id)
        if comment is None:
            raise HTTPException(status_code=404, detail="Comment not found")
        return comment

    @router.get("/get_all")
    def get_all_comments() -> list[CommentOut]:
        return service.get_all_comments()

    @router.post("/add", status_code=201)
    def add_comment(comment_in: CommentIn) -> CommentOut:
        return service.add_comment(comment_in)

    @router.put("/update/{comment_id}")
    def update_comment(comment_id: UUID, comment_in: CommentIn) -> CommentOut:
        comment = service.update_comment(comment_in, comment_id)
        if comment is None:
            raise HTTPException(status_code=404, detail="Comment not found")
        return comment

    @router.delete("/delete/{comment_id}", status_code=204)
    def delete_comment(comment_id: UUID) -> Response:
        service.delete_comment(comment_id)
        return Response(status_code=204)

    return router
