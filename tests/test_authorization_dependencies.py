import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from server.Auth.auth_dependencies import get_current_user, require_roles
from server.Models.Enams import RoleEnum
from server.Models.user import User


def create_client(role: RoleEnum) -> TestClient:
    app = FastAPI()

    @app.get(
        "/admin-only",
        dependencies=[Depends(require_roles(RoleEnum.ADMIN))],
    )
    def admin_only():
        return {"detail": "allowed"}

    app.dependency_overrides[get_current_user] = lambda: User(
        username="test-user",
        password="hashed-password",
        role=role,
        name="Test User",
        phone="0000000000",
    )
    return TestClient(app)


def test_admin_can_access_admin_only_endpoint():
    with create_client(RoleEnum.ADMIN) as client:
        response = client.get("/admin-only")

    assert response.status_code == 200
    assert response.json() == {"detail": "allowed"}


@pytest.mark.parametrize(
    "role",
    [RoleEnum.DEVELOPER, RoleEnum.VIEWER],
)
def test_non_admin_cannot_access_admin_only_endpoint(role):
    with create_client(role) as client:
        response = client.get("/admin-only")

    assert response.status_code == 403
    assert response.json() == {"detail": "Permission denied"}


def test_require_roles_needs_at_least_one_allowed_role():
    with pytest.raises(ValueError, match="At least one allowed role"):
        require_roles()
