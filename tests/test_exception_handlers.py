from fastapi import FastAPI
from fastapi.testclient import TestClient

from server.Exceptions.handlers import register_exception_handlers
from server.Models.user import UserAlreadyExists


def test_user_already_exists_returns_conflict():
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/duplicate-user")
    def duplicate_user():
        raise UserAlreadyExists("existing-user")

    with TestClient(app) as client:
        response = client.get("/duplicate-user")

    assert response.status_code == 409
    assert response.json() == {
        "detail": "A user with this username already exists"
    }
