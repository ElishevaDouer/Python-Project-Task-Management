from typing import Any
from uuid import UUID

import uuid

import bcrypt

from server.Models.user import User, UserNotFound
from server.Repositories.interfaces.interface_user_repository import I_User_Repository
from server.Schemas.user_schemas import UserOut, UserIn
from server.Services.Map.User_Map import User_to_User_out,  User_in_to_User



class User_Service:
    def __init__(self, repo: I_User_Repository):
        self.repo = repo

    @staticmethod
    def _hash_password(password: str) -> str:
        password_bytes = password.encode("utf-8")
        return bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode("utf-8")

    def get_user(self, id_user: UUID) -> UserOut:
        user = self.repo.get_user_(id_user)
        if user is None:
            raise UserNotFound(id_user)
        return User_to_User_out(user)


    def get_all_users(self) -> list[UserOut]:
        users = self.repo.get_all_user_()
        if users is None:
            raise UserNotFound()
        return [User_to_User_out(user) for user in users]


    def add_user(self, user_in: UserIn) -> UserOut:
        id_user = uuid.uuid4()
        user_in.password = self._hash_password(user_in.password)
        user = User_in_to_User(user_in, id_user)
        new_user = self.repo.add_user_(user)
        if new_user:
            return User_to_User_out(new_user)
        raise ValueError()

    def update_user(self, user_in: UserIn, user_id: UUID) -> UserOut:
        user_in.password = self._hash_password(user_in.password)
        new_user = self.repo.update_user_(User_in_to_User(user_in, user_id))
        if new_user:
            return User_to_User_out(new_user)
        raise UserNotFound(user_id)

    def delete_user(self, user_id: UUID):
        self.repo.delete_user_(user_id)
