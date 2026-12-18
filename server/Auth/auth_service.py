import bcrypt

from server.Auth.jwt_utils import create_access_token
from server.Repositories.interfaces.interface_user_repository import I_User_Repository
from server.Models.user import User
from server.Schemas.auth_schemas import LoginIn


class InvalidCredentials(Exception):
    pass


class AuthService:
    def __init__(self, repository: I_User_Repository):
        self.repository = repository

    def login(self, login: LoginIn) -> tuple[User, str]:
        user = self.repository.get_user_by_username(login.username)
        if user is None:
            raise InvalidCredentials()

        password_matches = bcrypt.checkpw(
            login.password.encode("utf-8"),
            user.password.encode("utf-8"),
        )
        if not password_matches:
            raise InvalidCredentials()

        token = create_access_token(user.id, user.role.value)
        return user, token