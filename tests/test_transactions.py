import pytest
from fastapi.testclient import TestClient


TX_PAYLOAD = {
    "amount": 500.0,
    "type": "expense",
    "category": "Travel",
    "date": "2025-05-01",
    "notes": "Conference trip",
}


def auth(token): return {"Authorization": f"Bearer {token}"}


class TestListTransactions:
    def test_viewer_can_list(self, client, viewer_token, sample_transactions):
        r = client.get("/transactions/", headers=auth(viewer_token))
        assert r.status_code == 200
        data = r.json()
        assert "total" in data and "data" in data
        assert data["total"] == 7

    def test_filter_by_type(self, client, viewer_token, sample_transactions):
        r = client.get("/transactions/?type=income", headers=auth(viewer_token))
        assert r.status_code == 200
        assert all(t["type"] == "income" for t in r.json()["data"])

    def test_filter_by_category(self, client, viewer_token, sample_transactions):
        r = client.get("/transactions/?category=salary", headers=auth(viewer_token))
        assert r.status_code == 200
        assert all("salary" in t["category"].lower() for t in r.json()["data"])

    def test_filter_by_date_range(self, client, viewer_token, sample_transactions):
        r = client.get("/transactions/?date_from=2025-04-01&date_to=2025-04-30", headers=auth(viewer_token))
        assert r.status_code == 200
        assert all(t["date"] >= "2025-04-01" for t in r.json()["data"])

    def test_pagination(self, client, viewer_token, sample_transactions):
        r = client.get("/transactions/?page=1&page_size=3", headers=auth(viewer_token))
        data = r.json()
        assert data["page"] == 1
        assert data["page_size"] == 3
        assert len(data["data"]) == 3
        assert data["pages"] == 3   # 7 records / 3 per page → 3 pages


class TestCreateTransaction:
    def test_admin_can_create(self, client, admin_token):
        r = client.post("/transactions/", json=TX_PAYLOAD, headers=auth(admin_token))
        assert r.status_code == 201
        body = r.json()
        assert body["category"] == "Travel"
        assert body["amount"] == 500.0

    def test_viewer_cannot_create(self, client, viewer_token):
        r = client.post("/transactions/", json=TX_PAYLOAD, headers=auth(viewer_token))
        assert r.status_code == 403

    def test_analyst_cannot_create(self, client, analyst_token):
        r = client.post("/transactions/", json=TX_PAYLOAD, headers=auth(analyst_token))
        assert r.status_code == 403

    def test_negative_amount_rejected(self, client, admin_token):
        bad = {**TX_PAYLOAD, "amount": -100}
        r = client.post("/transactions/", json=bad, headers=auth(admin_token))
        assert r.status_code == 422

    def test_zero_amount_rejected(self, client, admin_token):
        bad = {**TX_PAYLOAD, "amount": 0}
        r = client.post("/transactions/", json=bad, headers=auth(admin_token))
        assert r.status_code == 422

    def test_empty_category_rejected(self, client, admin_token):
        bad = {**TX_PAYLOAD, "category": "   "}
        r = client.post("/transactions/", json=bad, headers=auth(admin_token))
        assert r.status_code == 422


class TestUpdateTransaction:
    def test_admin_can_update(self, client, admin_token, sample_transactions):
        tx_id = sample_transactions[0].id
        r = client.patch(f"/transactions/{tx_id}", json={"notes": "updated note"}, headers=auth(admin_token))
        assert r.status_code == 200
        assert r.json()["notes"] == "updated note"

    def test_viewer_cannot_update(self, client, viewer_token, sample_transactions):
        r = client.patch(f"/transactions/{sample_transactions[0].id}", json={"notes": "x"}, headers=auth(viewer_token))
        assert r.status_code == 403

    def test_update_nonexistent(self, client, admin_token):
        r = client.patch("/transactions/99999", json={"notes": "x"}, headers=auth(admin_token))
        assert r.status_code == 404


class TestDeleteTransaction:
    def test_soft_delete_hides_record(self, client, admin_token, sample_transactions):
        tx_id = sample_transactions[0].id
        r = client.delete(f"/transactions/{tx_id}", headers=auth(admin_token))
        assert r.status_code == 204
        # Deleted record should return 404
        r2 = client.get(f"/transactions/{tx_id}", headers=auth(admin_token))
        assert r2.status_code == 404

    def test_viewer_cannot_delete(self, client, viewer_token, sample_transactions):
        r = client.delete(f"/transactions/{sample_transactions[0].id}", headers=auth(viewer_token))
        assert r.status_code == 403

    def test_delete_nonexistent(self, client, admin_token):
        r = client.delete("/transactions/99999", headers=auth(admin_token))
        assert r.status_code == 404
