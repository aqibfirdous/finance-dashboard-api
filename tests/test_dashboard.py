import pytest
from fastapi.testclient import TestClient


def auth(token): return {"Authorization": f"Bearer {token}"}


class TestSummary:
    def test_viewer_can_access(self, client, viewer_token, sample_transactions):
        r = client.get("/dashboard/summary", headers=auth(viewer_token))
        assert r.status_code == 200
        body = r.json()
        assert body["total_income"]   == 10800.0
        assert body["total_expenses"] == 2020.0
        assert body["net_balance"]    == 8780.0
        assert body["transaction_count"] == 7

    def test_date_range_filter(self, client, admin_token, sample_transactions):
        r = client.get("/dashboard/summary?date_from=2025-03-01&date_to=2025-03-31", headers=auth(admin_token))
        body = r.json()
        assert body["total_income"]   == 5000.0
        assert body["total_expenses"] == 1450.0


class TestCategoryBreakdown:
    def test_analyst_can_access(self, client, analyst_token, sample_transactions):
        r = client.get("/dashboard/category-breakdown", headers=auth(analyst_token))
        assert r.status_code == 200
        assert len(r.json()) > 0

    def test_viewer_blocked(self, client, viewer_token, sample_transactions):
        r = client.get("/dashboard/category-breakdown", headers=auth(viewer_token))
        assert r.status_code == 403

    def test_filter_by_type(self, client, admin_token, sample_transactions):
        r = client.get("/dashboard/category-breakdown?type=expense", headers=auth(admin_token))
        assert all(row["type"] == "expense" for row in r.json())


class TestMonthlyTrends:
    def test_analyst_can_access(self, client, analyst_token, sample_transactions):
        r = client.get("/dashboard/monthly-trends", headers=auth(analyst_token))
        assert r.status_code == 200
        assert len(r.json()) > 0

    def test_viewer_blocked(self, client, viewer_token):
        r = client.get("/dashboard/monthly-trends", headers=auth(viewer_token))
        assert r.status_code == 403

    def test_year_filter(self, client, admin_token, sample_transactions):
        r = client.get("/dashboard/monthly-trends?year=2025", headers=auth(admin_token))
        periods = [m["period"] for m in r.json()]
        assert all(p.startswith("2025") for p in periods)
        assert "2025-03" in periods
        assert "2025-04" in periods

    def test_trend_values_correct(self, client, admin_token, sample_transactions):
        r = client.get("/dashboard/monthly-trends?year=2025", headers=auth(admin_token))
        march = next(m for m in r.json() if m["period"] == "2025-03")
        assert march["income"]   == 5000.0
        assert march["expenses"] == 1450.0
        assert march["net"]      == 3550.0


class TestTopCategories:
    def test_top_expense_categories(self, client, admin_token, sample_transactions):
        r = client.get("/dashboard/top-categories?type=expense&top_n=3", headers=auth(admin_token))
        assert r.status_code == 200
        assert len(r.json()) <= 3

    def test_viewer_blocked(self, client, viewer_token):
        r = client.get("/dashboard/top-categories", headers=auth(viewer_token))
        assert r.status_code == 403


class TestRecentActivity:
    def test_viewer_can_access(self, client, viewer_token, sample_transactions):
        r = client.get("/dashboard/recent-activity?limit=5", headers=auth(viewer_token))
        assert r.status_code == 200
        assert len(r.json()) <= 5

    def test_limit_respected(self, client, admin_token, sample_transactions):
        r = client.get("/dashboard/recent-activity?limit=3", headers=auth(admin_token))
        assert len(r.json()) == 3
