from uuid import UUID
from fastapi import APIRouter, HTTPException

from server.Models.user import UserNotFound, User
from server.Schemas.user_schemas import User_out, User_in
from server.Services.user_service import User_Service


def router(service: User_Service) -> APIRouter:
    router = APIRouter(prefix="/user")

    @router.get("/get/{user_id}", status_code=201)
    def get_user(user_id: UUID):
        user = service.get_user(user_id)
        if user:
            return user
        raise UserNotFound(status_code=404, content='the user not exists')


    @router.get("/get_all", status_code=201)
    def get_user():
        users = service.get_all_users()
        if users:
            return users
        raise UserNotFound()


    @router.post("/add", response_model=User_out)
    def add_user(user_in: User_in):
        user_out = service.add_user(user_in)
        if user_out:
            return user_out
        raise ValueError(status_code=420)

    @router.put("/update/{user_id}", response_model=User_out)
    def update_user(user_id: UUID, user_in: User_in):
        user_out = service.update_user(user_in, user_id)
        if user_out:
            return user_out
        raise UserNotFound(user_id)

    @router.delete("/delete/{user_id}")
    def delete_user(user_id: UUID):
        try:
            service.delete_user(user_id)
            return "the deleted successful"
        except:
            raise UserNotFound(user_id, status_code=305)

    return router