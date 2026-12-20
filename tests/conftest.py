import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from server.Auth.auth_dependencies import get_current_user
from server.Controllers.user_controller import user_router
from server.DB.dependencies import get_user_service
from server.Exceptions.handlers import register_exception_handlers
from server.Models.Enams import RoleEnum
from server.Models.user import User
from server.Repositories.orm import Base
from server.Repositories.user_repository import User_Repository
from server.Services.user_service import User_Service


@pytest.fixture
def session_factory(tmp_path):
    database_path = tmp_path / "test.db"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    try:
        yield factory
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def db_session(session_factory):
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def client(session_factory):
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(user_router())

    def override_user_service():
        session: Session = session_factory()
        try:
            yield User_Service(User_Repository(session))
        finally:
            session.close()

    app.dependency_overrides[get_user_service] = override_user_service
    app.dependency_overrides[get_current_user] = lambda: User(
        username="test-admin",
        password="hashed-password",
        role=RoleEnum.ADMIN,
        name="Test Admin",
        phone="0000000000",
    )
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
