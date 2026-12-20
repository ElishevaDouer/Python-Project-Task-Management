from uuid import UUID
from fastapi import APIRouter, Depends, Response

from server.Auth.auth_dependencies import require_roles
from server.DB.dependencies import get_user_service
from server.Models.Enams import RoleEnum
from server.Schemas.user_schemas import UserIn, UserOut
from server.Services.user_service import User_Service


def user_router() -> APIRouter:
    router = APIRouter(
        prefix="/user",
        tags=["User"],
        dependencies=[Depends(require_roles(RoleEnum.ADMIN))],
    )

    @router.get("/get/{user_id}", response_model=UserOut)
    def get_user(
        user_id: UUID,
        service: User_Service = Depends(get_user_service),
    ):
        return service.get_user(user_id)


    @router.get("/get_all", response_model=list[UserOut])
    def get_all_users(service: User_Service = Depends(get_user_service)):
        return service.get_all_users()


    @router.post("/add", response_model=UserOut, status_code=201)
    def add_user(
        user_in: UserIn,
        service: User_Service = Depends(get_user_service),
    ):
        return service.add_user(user_in)

    @router.put("/update/{user_id}", response_model=UserOut)
    def update_user(
        user_id: UUID,
        user_in: UserIn,
        service: User_Service = Depends(get_user_service),
    ):
        return service.update_user(user_in, user_id)

    @router.delete("/delete/{user_id}", status_code=204)
    def delete_user(
        user_id: UUID,
        service: User_Service = Depends(get_user_service),
    ) -> Response:
        service.delete_user(user_id)
        return Response(status_code=204)

    return router