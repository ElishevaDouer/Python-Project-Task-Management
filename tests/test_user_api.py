from datetime import datetime
from uuid import uuid4


def user_payload(username="developer", password="test-password"):
    return {
        "username": username,
        "password": password,
        "role": "developer",
        "name": "Test Developer",
        "phone": "0000000000",
    }


def test_create_and_get_user(client):
    created = client.post("/user/add", json=user_payload())

    assert created.status_code == 201
    assert created.json()["username"] == "developer"
    assert "password" not in created.json()

    user_id = created.json()["id"]
    fetched = client.get(f"/user/get/{user_id}")

    assert fetched.status_code == 200
    assert fetched.json()["id"] == user_id
    assert fetched.json()["username"] == "developer"
    assert "password" not in fetched.json()


def test_get_all_users_returns_empty_list_when_there_are_no_users(client):
    response = client.get("/user/get_all")

    assert response.status_code == 200
    assert response.json() == []


def test_update_user_changes_fields_and_password(client):
    created = client.post("/user/add", json=user_payload())
    user_id = created.json()["id"]

    response = client.put(
        f"/user/update/{user_id}",
        json=user_payload(username="renamed-developer", password="new-password"),
    )

    assert response.status_code == 200
    assert response.json()["username"] == "renamed-developer"
    assert "password" not in response.json()


def test_duplicate_username_on_create_returns_conflict(client):
    client.post("/user/add", json=user_payload())

    response = client.post("/user/add", json=user_payload())

    assert response.status_code == 409
    assert response.json() == {
        "detail": "A user with this username already exists"
    }


def test_duplicate_username_on_update_returns_conflict(client):
    first = client.post("/user/add", json=user_payload("first"))
    second = client.post("/user/add", json=user_payload("second"))

    response = client.put(
        f"/user/update/{first.json()['id']}",
        json=user_payload("second"),
    )

    assert response.status_code == 409
    assert client.get(f"/user/get/{first.json()['id']}").json()["username"] == "first"
    assert client.get(f"/user/get/{second.json()['id']}").json()["username"] == "second"


def test_invalid_user_payload_returns_validation_error(client):
    response = client.post(
        "/user/add",
        json={"username": "missing-fields", "password": "test-password"},
    )

    assert response.status_code == 422


def test_get_unknown_user_returns_not_found(client):
    response = client.get(f"/user/get/{uuid4()}")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_delete_user(client):
    created = client.post("/user/add", json=user_payload())
    user_id = created.json()["id"]

    response = client.delete(f"/user/delete/{user_id}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/user/get/{user_id}").status_code == 404


def test_delete_unknown_user_returns_not_found(client):
    response = client.delete(f"/user/delete/{uuid4()}")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_delete_user_referenced_by_project_returns_conflict(client, session_factory):
    from server.Models import Enams
    from server.Models.user import User
    from server.Repositories.orm import ProjectRow
    from server.Repositories.user_repository import User_Repository

    session = session_factory()
    try:
        admin = User(
            username="project-admin",
            password="test-password-hash",
            role=Enams.RoleEnum.ADMIN,
            name="Project Admin",
            phone="0000000000",
        )
        User_Repository(session).add_user_(admin)
        session.add(
            ProjectRow(
                id=uuid4(),
                project_name="Owned project",
                description="References the admin account",
                created_at=datetime.now(),
                admin_id=admin.id,
            )
        )
        session.commit()
        admin_id = admin.id
    finally:
        session.close()

    response = client.delete(f"/user/delete/{admin_id}")

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Cannot delete a user that is referenced by other records"
    }
