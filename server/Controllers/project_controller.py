from typing import Any
from uuid import UUID

from fastapi import APIRouter, HTTPException, Response

from server.Schemas.project_schema import ProjectIn, ProjectOut


def router(service: Any) -> APIRouter:
    router = APIRouter(prefix="/project")

    @router.get("/get/{project_id}")
    def get_project(project_id: UUID) -> ProjectOut:
        project = service.get_project(project_id)
        if project is None:
            raise HTTPException(status_code=404, detail="Project not found")
        return project

    @router.get("/get_all")
    def get_all_projects() -> list[ProjectOut]:
        return service.get_all_projects()

    @router.post("/add", status_code=201)
    def add_project(project_in: ProjectIn) -> ProjectOut:
        return service.add_project(project_in)

    @router.delete("/delete/{project_id}", status_code=204)
    def delete_project(project_id: UUID) -> Response:
        service.delete_project(project_id)
        return Response(status_code=204)

    return router
