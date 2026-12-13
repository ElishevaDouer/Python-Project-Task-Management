from typing import Any, Generator
from uuid import UUID

import uuid

from server.Models.Enams import RoleEnum
from server.Models.user import User, UserNotFound
from server.Repositories.interfaces.interface_user_repository import I_User_Repository
from server.Schemas.user_schemas import User_out, User_in
from server.Services.Map.User_Map import User_to_User_out, User_in_to_User


class User_Service:
    def __init__(self, repo: I_User_Repository):
        self.repo = repo

    def get_user(self, id_user: UUID) -> User_out:
        user = self.repo.get_user_(id_user)
        if user is None:
            raise UserNotFound(id_user)
        return User_to_User_out(user)


    def get_all_users(self) -> Generator[User_out, Any, None]:
        users = self.repo.get_all_user_()
        users_out = (User_to_User_out(u) for u in users)
        if users is None:
            raise UserNotFound()
        return users_out


    def add_user(self, user_in: User_in) -> User_out:
        id_user = uuid.uuid4()
        user = User_in_to_User(user_in, id_user)
        new_user = self.repo.add_user_(user)
        if new_user:
            return User_to_User_out(new_user) 
        raise ValueError()

    def update_user(self, user_in: User_in, user_id: UUID) -> User_out:
        new_user = self.repo.update_user_(User_in_to_User(user_in, user_id))
        if new_user:
            return User_to_User_out(new_user)
        raise UserNotFound(user_id)

    def delete_user(self, user_id: UUID):
#         אם אין לו משימות
        try:
            self.repo.delete_user_(user_id)
        except:
            raise UserNotFound(user_id, status_code=411)

