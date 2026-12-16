import bcrypt
import pytest
from uuid import uuid4

from server.Models import Enams
from server.Models.user import User, UserNotFound
from server.Schemas.user_schemas import UserIn
from server.Services.user_service import User_Service


def make_user(user_id, username="developer", password="old-password"):
    return User(
        id=user_id,
        username=username,
        password=password,
        role=Enams.RoleEnum.DEVELOPER,
        name="Test Developer",
        phone="0000000000",
    )


def make_input(username="developer", password="new-password"):
    return UserIn(
        username=username,
        password=password,
        role=Enams.RoleEnum.DEVELOPER,
        name="Test Developer",
        phone="0000000000",
    )


class FakeUserRepository:
    def __init__(self, users=None):
        self.users = {user.id: user for user in users or []}

    def add_user_(self, user):
        self.users[user.id] = user
        return user

    def get_user_(self, user_id):
        return self.users.get(user_id)

    def get_all_user_(self):
        return list(self.users.values())

    def update_user_(self, user):
        if user.id not in self.users:
            raise UserNotFound(user.id)
        self.users[user.id] = user
        return user

    def delete_user_(self, user_id):
        if user_id not in self.users:
            raise UserNotFound(user_id)
        del self.users[user_id]


def test_add_user_hashes_password_and_does_not_return_it():
    repository = FakeUserRepository()
    service = User_Service(repository)

    result = service.add_user(make_input(password="create-password"))

    saved_user = repository.get_user_(result.id)
    assert saved_user.password != "create-password"
    assert bcrypt.checkpw(
        b"create-password",
        saved_user.password.encode("utf-8"),
    )
    assert not hasattr(result, "password")


def test_get_user_returns_user_without_password():
    user = make_user(uuid4())
    service = User_Service(FakeUserRepository([user]))

    result = service.get_user(user.id)

    assert result.id == user.id
    assert result.username == user.username
    assert not hasattr(result, "password")


def test_get_user_raises_not_found_for_unknown_id():
    service = User_Service(FakeUserRepository())

    with pytest.raises(UserNotFound):
        service.get_user(uuid4())


def test_get_all_users_returns_all_users_without_passwords():
    users = [
        make_user(uuid4(), username="dev-one"),
        make_user(uuid4(), username="dev-two"),
    ]
    service = User_Service(FakeUserRepository(users))

    results = list(service.get_all_users())

    assert {user.username for user in results} == {"dev-one", "dev-two"}
    assert all(not hasattr(user, "password") for user in results)


def test_update_user_hashes_new_password():
    user = make_user(uuid4())
    repository = FakeUserRepository([user])
    service = User_Service(repository)

    result = service.update_user(make_input(password="updated-password"), user.id)

    saved_user = repository.get_user_(user.id)
    assert result.id == user.id
    assert bcrypt.checkpw(
        b"updated-password",
        saved_user.password.encode("utf-8"),
    )
    assert not hasattr(result, "password")


def test_update_user_raises_not_found_for_unknown_id():
    service = User_Service(FakeUserRepository())

    with pytest.raises(UserNotFound):
        service.update_user(make_input(), uuid4())


def test_delete_user_removes_existing_user():
    user = make_user(uuid4())
    repository = FakeUserRepository([user])
    service = User_Service(repository)

    service.delete_user(user.id)

    assert repository.get_user_(user.id) is None


def test_delete_user_raises_not_found_for_unknown_id():
    service = User_Service(FakeUserRepository())

    with pytest.raises(UserNotFound):
        service.delete_user(uuid4())
