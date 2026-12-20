from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Response

from server.Auth.auth_dependencies import get_current_user, require_roles
from server.DB.dependencies import get_task_service
from server.Models.Enams import PriorityEnum, RoleEnum, StatusEnum
from server.Models.user import User
from server.Schemas.task_schema import (
    TaskIn,
    TaskOut,
    TaskReturnIn,
    TaskUpdate,
)
from server.Services.task_service import Task_Service


def task_router() -> APIRouter:
    router = APIRouter(prefix="/task", tags=["Task"])

    @router.get("/get_all")
    def get_all_tasks(
        search: str | None = None,
        status: StatusEnum | None = None,
        priority: PriorityEnum | None = None,
        developer_id: UUID | None = None,
        project_id: UUID | None = None,
        due_date: date | None = None,
        current_user: User = Depends(get_current_user),
        service: Task_Service = Depends(get_task_service),
    ) -> list[TaskOut]:
        if any(
            value is not None
            for value in (
                search,
                status,
                priority,
                developer_id,
                project_id,
                due_date,
            )
        ):
            return service.search_tasks(
                current_user=current_user,
                search=search,
                status=status,
                priority=priority,
                developer_id=developer_id,
                project_id=project_id,
                due_date=due_date,
            )
        return service.get_all_tasks()

    @router.get("/get/{task_id}", response_model=TaskOut)
    @router.get("/{task_id}", response_model=TaskOut)
    def get_task(
        task_id: UUID,
        service: Task_Service = Depends(get_task_service),
    ) -> TaskOut:
        return service.get_task(task_id)

    @router.get("/get_by_dev/{dev_id}")
    def get_tasks_by_developer(
        dev_id: UUID,
        service: Task_Service = Depends(get_task_service),
    ) -> list[TaskOut]:
        return service.get_tasks_by_developer(dev_id)

    @router.get("/get_by_project/{project_id}")
    def get_tasks_by_project(
        project_id: UUID,
        service: Task_Service = Depends(get_task_service),
    ) -> list[TaskOut]:
        return service.get_tasks_by_project(project_id)

    @router.get("/get_unassigned")
    def get_unassigned_tasks(
        service: Task_Service = Depends(get_task_service),
    ) -> list[TaskOut]:
        return service.get_unassigned_tasks()

    @router.post("/claim/{task_id}", response_model=TaskOut)
    @router.post("/{task_id}/claim", response_model=TaskOut)
    def claim_task(
        task_id: UUID,
        developer: User = Depends(require_roles(RoleEnum.DEVELOPER)),
        service: Task_Service = Depends(get_task_service),
    ) -> TaskOut:
        return service.claim_task(task_id, developer)

    @router.post("/submit/{task_id}", response_model=TaskOut)
    @router.post("/{task_id}/submit", response_model=TaskOut)
    def submit_task(
        task_id: UUID,
        developer: User = Depends(require_roles(RoleEnum.DEVELOPER)),
        service: Task_Service = Depends(get_task_service),
    ) -> TaskOut:
        return service.submit_task(task_id, developer)

    @router.post("/approve/{task_id}", response_model=TaskOut)
    @router.post("/{task_id}/approve", response_model=TaskOut)
    def approve_task(
        task_id: UUID,
        admin: User = Depends(require_roles(RoleEnum.ADMIN)),
        service: Task_Service = Depends(get_task_service),
    ) -> TaskOut:
        return service.approve_task(task_id, admin)

    @router.post("/return/{task_id}", response_model=TaskOut)
    @router.post("/{task_id}/return", response_model=TaskOut)
    def return_task(
        task_id: UUID,
        return_in: TaskReturnIn,
        admin: User = Depends(require_roles(RoleEnum.ADMIN)),
        service: Task_Service = Depends(get_task_service),
    ) -> TaskOut:
        return service.return_task(task_id, admin, return_in.content)

    @router.post("/resume/{task_id}", response_model=TaskOut)
    @router.post("/{task_id}/resume", response_model=TaskOut)
    def resume_task(
        task_id: UUID,
        developer: User = Depends(require_roles(RoleEnum.DEVELOPER)),
        service: Task_Service = Depends(get_task_service),
    ) -> TaskOut:
        return service.resume_task(task_id, developer)

    @router.post("/add", response_model=TaskOut, status_code=201)
    def add_task(
        task_in: TaskIn,
        service: Task_Service = Depends(get_task_service),
    ) -> TaskOut:
        return service.add_task(task_in)

    @router.patch("/{task_id}", response_model=TaskOut)
    @router.put("/update/{task_id}", response_model=TaskOut)
    def update_task(
        task_id: UUID,
        task_update: TaskUpdate,
        service: Task_Service = Depends(get_task_service),
    ) -> TaskOut:
        return service.update_task(task_id, task_update)

    @router.delete("/{task_id}", status_code=204)
    @router.delete("/delete/{task_id}", status_code=204)
    def delete_task(
        task_id: UUID,
        service: Task_Service = Depends(get_task_service),
    ) -> Response:
        service.delete_task(task_id)
        return Response(status_code=204)

    return router
