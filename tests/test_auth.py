import pytest
from fastapi.testclient import TestClient
from app.models.user import User


class TestLogin:
    def test_login_success(self, client: TestClient, admin_user: User):
        r = client.post("/auth/login", json={"username": "admin", "password": "admin123"})
        assert r.status_code == 200
        data = r.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    def test_login_wrong_password(self, client: TestClient, admin_user: User):
        r = client.post("/auth/login", json={"username": "admin", "password": "wrong"})
        assert r.status_code == 401
        assert "Incorrect" in r.json()["detail"]

    def test_login_unknown_user(self, client: TestClient):
        r = client.post("/auth/login", json={"username": "ghost", "password": "x"})
        assert r.status_code == 401

    def test_login_inactive_user(self, client: TestClient, session, viewer_user: User):
        viewer_user.is_active = False
        session.add(viewer_user); session.commit()
        r = client.post("/auth/login", json={"username": "viewer", "password": "viewer123"})
        assert r.status_code == 403


class TestMe:
    def test_me_returns_current_user(self, client: TestClient, admin_token: str, admin_user: User):
        r = client.get("/auth/me", headers={"Authorization": f"Bearer {admin_token}"})
        assert r.status_code == 200
        assert r.json()["username"] == "admin"

    def test_me_without_token(self, client: TestClient):
        r = client.get("/auth/me")
        assert r.status_code == 403

    def test_me_invalid_token(self, client: TestClient):
        r = client.get("/auth/me", headers={"Authorization": "Bearer bad.token.here"})
        assert r.status_code == 401
