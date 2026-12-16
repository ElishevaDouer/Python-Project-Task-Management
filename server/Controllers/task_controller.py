from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, Response

from server.Schemas.task_schema import TaskIn, TaskOut


def router(service: Any) -> APIRouter:
    router = APIRouter(prefix="/task")

    @router.get("/get/{task_id}")
    def get_task(task_id: UUID) -> TaskOut:
        task = service.get_task(task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return task

    @router.get("/get_all")
    def get_all_tasks() -> list[TaskOut]:
        return service.get_all_tasks()

    @router.get("/get_by_dev/{dev_id}")
    def get_tasks_by_developer(dev_id: UUID) -> list[TaskOut]:
        return service.get_tasks_by_developer(dev_id)

    @router.get("/get_unassigned")
    def get_all_tasks() -> list[TaskOut]:
        return service.get_all_tasks()

    @router.post("/add", status_code=201)
    def add_task(task_in: TaskIn) -> TaskOut:
        return service.add_task(task_in)

    @router.put("/update/{task_id}")
    def update_task(task_id: UUID, task_in: TaskIn) -> TaskOut:
        task = service.update_task(task_in, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return task

    @router.delete("/delete/{task_id}", status_code=204)
    def delete_task(task_id: UUID) -> Response:
        service.delete_task(task_id)
        return Response(status_code=204)

    return router
