from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from server.Auth.jwt_utils import create_access_token
from server.Middleware.authentication_middleware import (
    register_authentication_middleware,
)


def create_client() -> TestClient:
    app = FastAPI()
    register_authentication_middleware(app)

    @app.get("/protected")
    def protected(request: Request):
        return {
            "user_id": str(request.state.user_id),
            "role": request.state.user_role.value,
        }

    @app.post("/auth/login")
    def login():
        return {"detail": "login route is public"}

    return TestClient(app)


def test_protected_route_rejects_missing_token():
    with create_client() as client:
        response = client.get("/protected")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_protected_route_rejects_invalid_token():
    with create_client() as client:
        client.cookies.set("access_token", "invalid.token.value")
        response = client.get("/protected")

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid or expired token"}


def test_protected_route_accepts_valid_token_and_exposes_identity():
    user_id = uuid4()
    with create_client() as client:
        client.cookies.set("access_token", create_access_token(user_id, "viewer"))
        response = client.get("/protected")

    assert response.status_code == 200
    assert response.json() == {"user_id": str(user_id), "role": "viewer"}


def test_login_route_is_public():
    with create_client() as client:
        response = client.post("/auth/login")

    assert response.status_code == 200
