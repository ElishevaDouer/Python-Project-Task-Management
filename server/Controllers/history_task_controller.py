from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, Response

from server.Schemas.history_task_schema import HistoryTaskIn, HistoryTaskOut


def router(service: Any) -> APIRouter:
    router = APIRouter(prefix="/history_task")

    @router.get("/get/{history_task_id}")
    def get_history_task(history_task_id: UUID) -> HistoryTaskOut:
        history_task = service.get_history_task(history_task_id)
        if history_task is None:
            raise HTTPException(status_code=404, detail="History task not found")
        return history_task

    @router.get("/get_all")
    def get_all_history_tasks() -> list[HistoryTaskOut]:
        return service.get_all_history_tasks()

    @router.post("/add", status_code=201)
    def add_history_task(history_task_in: HistoryTaskIn) -> HistoryTaskOut:
        return service.add_history_task(history_task_in)

    @router.put("/update/{history_task_id}")
    def update_history_task(
        history_task_id: UUID, history_task_in: HistoryTaskIn
    ) -> HistoryTaskOut:
        history_task = service.update_history_task(history_task_in, history_task_id)
        if history_task is None:
            raise HTTPException(status_code=404, detail="History task not found")
        return history_task

    @router.delete("/delete/{history_task_id}", status_code=204)
    def delete_history_task(history_task_id: UUID) -> Response:
        service.delete_history_task(history_task_id)
        return Response(status_code=204)

    return router
