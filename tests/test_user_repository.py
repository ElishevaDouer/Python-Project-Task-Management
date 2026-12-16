from datetime import datetime
from uuid import uuid4

import pytest

from server.Models import Enams
from server.Models.user import User, UserAlreadyExists, UserNotFound, UserInUse
from server.Repositories.orm import ProjectRow
from server.Repositories.user_repository import User_Repository


def make_user(username, user_id=None):
    return User(
        id=user_id or uuid4(),
        username=username,
        password="test-password-hash",
        role=Enams.RoleEnum.DEVELOPER,
        name=f"Name for {username}",
        phone="0000000000",
    )


def test_add_get_all_update_and_delete_user(db_session):
    repository = User_Repository(db_session)
    user = make_user("developer")

    repository.add_user_(user)

    assert repository.get_user_(user.id).username == "developer"
    assert [saved.username for saved in repository.get_all_user_()] == ["developer"]

    updated = make_user("updated-developer", user.id)
    repository.update_user_(updated)
    assert repository.get_user_(user.id).username == "updated-developer"

    repository.delete_user_(user.id)
    assert repository.get_user_(user.id) is None


def test_add_duplicate_username_raises_user_already_exists(db_session):
    repository = User_Repository(db_session)
    repository.add_user_(make_user("duplicate"))

    with pytest.raises(UserAlreadyExists):
        repository.add_user_(make_user("duplicate"))


def test_update_to_existing_username_raises_and_rolls_back(db_session):
    repository = User_Repository(db_session)
    first = make_user("first")
    second = make_user("second")
    repository.add_user_(first)
    repository.add_user_(second)

    with pytest.raises(UserAlreadyExists):
        repository.update_user_(make_user("second", first.id))

    assert repository.get_user_(first.id).username == "first"
    assert repository.get_user_(second.id).username == "second"


def test_get_and_delete_unknown_user_raise_not_found(db_session):
    repository = User_Repository(db_session)
    unknown_id = uuid4()

    assert repository.get_user_(unknown_id) is None
    with pytest.raises(UserNotFound):
        repository.delete_user_(unknown_id)


def test_delete_user_referenced_by_project_is_blocked(db_session):
    repository = User_Repository(db_session)
    admin = make_user("admin")
    repository.add_user_(admin)
    db_session.add(
        ProjectRow(
            id=uuid4(),
            project_name="Referenced project",
            description="Project keeps a foreign-key reference to its admin",
            created_at=datetime.now(),
            admin_id=admin.id,
        )
    )
    db_session.commit()

    with pytest.raises(UserInUse):
        repository.delete_user_(admin.id)

    assert repository.get_user_(admin.id) is not None
