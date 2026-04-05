import pytest
from fastapi.testclient import TestClient


def auth(token): return {"Authorization": f"Bearer {token}"}

NEW_USER = {"username": "newuser", "email": "new@test.com", "password": "secret123", "role": "viewer"}


class TestListUsers:
    def test_admin_can_list(self, client, admin_token, admin_user):
        r = client.get("/users/", headers=auth(admin_token))
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_viewer_cannot_list(self, client, viewer_token, viewer_user):
        r = client.get("/users/", headers=auth(viewer_token))
        assert r.status_code == 403

    def test_analyst_cannot_list(self, client, analyst_token, analyst_user):
        r = client.get("/users/", headers=auth(analyst_token))
        assert r.status_code == 403


class TestCreateUser:
    def test_admin_can_create(self, client, admin_token):
        r = client.post("/users/", json=NEW_USER, headers=auth(admin_token))
        assert r.status_code == 201
        body = r.json()
        assert body["username"] == "newuser"
        assert body["role"]     == "viewer"
        assert "hashed_password" not in body

    def test_viewer_cannot_create(self, client, viewer_token, viewer_user):
        r = client.post("/users/", json=NEW_USER, headers=auth(viewer_token))
        assert r.status_code == 403

    def test_duplicate_username_rejected(self, client, admin_token, admin_user):
        r = client.post("/users/", json={**NEW_USER, "username": "admin"}, headers=auth(admin_token))
        assert r.status_code == 400
        assert "Username" in r.json()["detail"]

    def test_short_username_rejected(self, client, admin_token):
        r = client.post("/users/", json={**NEW_USER, "username": "ab"}, headers=auth(admin_token))
        assert r.status_code == 422

    def test_short_password_rejected(self, client, admin_token):
        r = client.post("/users/", json={**NEW_USER, "password": "abc"}, headers=auth(admin_token))
        assert r.status_code == 422

    def test_invalid_email_rejected(self, client, admin_token):
        r = client.post("/users/", json={**NEW_USER, "email": "not-an-email"}, headers=auth(admin_token))
        assert r.status_code == 422


class TestUpdateUser:
    def test_admin_can_change_role(self, client, admin_token, viewer_user):
        r = client.patch(f"/users/{viewer_user.id}", json={"role": "analyst"}, headers=auth(admin_token))
        assert r.status_code == 200
        assert r.json()["role"] == "analyst"

    def test_admin_cannot_change_own_role(self, client, admin_token, admin_user):
        r = client.patch(f"/users/{admin_user.id}", json={"role": "viewer"}, headers=auth(admin_token))
        assert r.status_code == 400

    def test_admin_cannot_deactivate_self(self, client, admin_token, admin_user):
        r = client.patch(f"/users/{admin_user.id}", json={"is_active": False}, headers=auth(admin_token))
        assert r.status_code == 400

    def test_update_nonexistent_user(self, client, admin_token):
        r = client.patch("/users/99999", json={"role": "viewer"}, headers=auth(admin_token))
        assert r.status_code == 404


class TestDeleteUser:
    def test_admin_can_delete(self, client, admin_token, viewer_user):
        r = client.delete(f"/users/{viewer_user.id}", headers=auth(admin_token))
        assert r.status_code == 204

    def test_admin_cannot_delete_self(self, client, admin_token, admin_user):
        r = client.delete(f"/users/{admin_user.id}", headers=auth(admin_token))
        assert r.status_code == 400

    def test_delete_nonexistent(self, client, admin_token):
        r = client.delete("/users/99999", headers=auth(admin_token))
        assert r.status_code == 404
