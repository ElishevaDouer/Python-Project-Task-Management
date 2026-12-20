from uuid import UUID

from fastapi import APIRouter, Depends, Response

from server.Auth.auth_dependencies import get_current_user, require_roles
from server.DB.dependencies import get_project_service
from server.Models.Enams import RoleEnum
from server.Models.user import User
from server.Schemas.project_schema import ProjectIn, ProjectOut, ProjectUpdate
from server.Services.project_service import Project_Service


def project_router() -> APIRouter:
    router = APIRouter(prefix="/projects",tags=["Projects"])

    @router.get(
        "/get_all",
        response_model=list[ProjectOut],
        dependencies=[Depends(require_roles(RoleEnum.ADMIN, RoleEnum.VIEWER, RoleEnum.DEVELOPER)),],
    )
    def get_all_projects(
        service: Project_Service = Depends(get_project_service),
    ) -> list[ProjectOut]:
        return service.get_all_projects()

    @router.post(
        "/add",
        response_model=ProjectOut,
        status_code=201,
        dependencies=[Depends(require_roles(RoleEnum.ADMIN))],
    )
    def add_project(
        project_in: ProjectIn,
        current_user: User = Depends(get_current_user),
        service: Project_Service = Depends(get_project_service),
    ) -> ProjectOut:
        return service.add_project(project_in, current_user)

    @router.get(
        "/get/{project_id}",
        response_model=ProjectOut,
        dependencies=[
            Depends(require_roles(RoleEnum.ADMIN, RoleEnum.VIEWER, RoleEnum.DEVELOPER)),
        ],
    )
    def get_project(
        project_id: UUID,
        service: Project_Service = Depends(get_project_service),
    ) -> ProjectOut:
        return service.get_project(project_id)

    @router.put(
        "/update/{project_id}",
        response_model=ProjectOut,
        dependencies=[Depends(require_roles(RoleEnum.ADMIN))],
    )
    def update_project(
        project_id: UUID,
        project_in: ProjectUpdate,
        service: Project_Service = Depends(get_project_service),
    ) -> ProjectOut:
        return service.update_project(project_id, project_in)

    @router.delete(
        "/delete/{project_id}",
        status_code=204,
        dependencies=[Depends(require_roles(RoleEnum.ADMIN))],
    )
    def delete_project(
        project_id: UUID,
        service: Project_Service = Depends(get_project_service),
    ) -> Response:
        service.delete_project(project_id)
        return Response(status_code=204)

    return router
