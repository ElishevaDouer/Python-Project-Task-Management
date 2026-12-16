from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from server.DB import database
from server.DB.dependencies import get_user_service
from server.Services.user_service import User_Service


def test_each_request_gets_and_closes_its_own_session(monkeypatch):
    created_sessions = []

    class FakeSession:
        closed = False

        def close(self):
            self.closed = True

    def create_fake_session():
        session = FakeSession()
        created_sessions.append(session)
        return session

    monkeypatch.setattr(database, "SessionLocal", create_fake_session)

    app = FastAPI()

    @app.get("/session")
    def get_session_id(
        service: User_Service = Depends(get_user_service),
    ):
        return {"session_id": id(service.repo.session)}

    with TestClient(app) as client:
        first_response = client.get("/session")
        second_response = client.get("/session")

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert first_response.json()["session_id"] != second_response.json()["session_id"]
    assert len(created_sessions) == 2
    assert all(session.closed for session in created_sessions)
