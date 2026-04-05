from sqlmodel import Session, select, func, col
from sqlalchemy import extract
from typing import Optional, List
from datetime import date
from app.models.transaction import Transaction, TransactionType
from app.schemas.dashboard import SummaryResponse, CategoryTotal, MonthlyTrend, TopCategory
from app.schemas.transaction import TransactionResponse


class DashboardService:
    def __init__(self, session: Session):
        self.session = session

    # ── Shared base query ─────────────────────────────────────────────────────

    def _base(self, date_from: Optional[date] = None, date_to: Optional[date] = None):
        q = select(Transaction).where(Transaction.is_deleted == False)
        if date_from:
            q = q.where(Transaction.date >= date_from)
        if date_to:
            q = q.where(Transaction.date <= date_to)
        return q

    def _sum_by_type(
        self,
        tx_type: TransactionType,
        date_from: Optional[date],
        date_to: Optional[date],
    ) -> float:
        rows = self.session.exec(self._base(date_from, date_to)).all()
        total = sum(r.amount for r in rows if r.type == tx_type)
        return round(total, 2)

    # ── Summary ───────────────────────────────────────────────────────────────

    def get_summary(
        self,
        date_from: Optional[date] = None,
        date_to:   Optional[date] = None,
    ) -> SummaryResponse:
        rows = self.session.exec(self._base(date_from, date_to)).all()
        income   = round(sum(r.amount for r in rows if r.type == TransactionType.income),  2)
        expenses = round(sum(r.amount for r in rows if r.type == TransactionType.expense), 2)
        return SummaryResponse(
            total_income=income,
            total_expenses=expenses,
            net_balance=round(income - expenses, 2),
            transaction_count=len(rows),
        )

    # ── Category breakdown ────────────────────────────────────────────────────

    def get_category_breakdown(
        self,
        tx_type:   Optional[TransactionType] = None,
        date_from: Optional[date] = None,
        date_to:   Optional[date] = None,
    ) -> List[CategoryTotal]:
        rows = self.session.exec(self._base(date_from, date_to)).all()

        # Group in Python — avoids dialect-specific SQL aggregation quirks
        buckets: dict[tuple, dict] = {}
        for r in rows:
            if tx_type and r.type != tx_type:
                continue
            key = (r.category, r.type)
            if key not in buckets:
                buckets[key] = {"category": r.category, "type": r.type, "total": 0.0, "count": 0}
            buckets[key]["total"] += r.amount
            buckets[key]["count"] += 1

        result = [
            CategoryTotal(
                category=v["category"],
                type=v["type"],
                total=round(v["total"], 2),
                count=v["count"],
            )
            for v in buckets.values()
        ]
        return sorted(result, key=lambda x: x.total, reverse=True)

    # ── Monthly trends ────────────────────────────────────────────────────────

    def get_monthly_trends(self, year: Optional[int] = None) -> List[MonthlyTrend]:
        rows = self.session.exec(
            select(Transaction).where(Transaction.is_deleted == False)
        ).all()

        buckets: dict[str, dict] = {}
        for r in rows:
            if year and r.date.year != year:
                continue
            key = f"{r.date.year}-{r.date.month:02d}"
            if key not in buckets:
                buckets[key] = {"period": key, "income": 0.0, "expenses": 0.0}
            if r.type == TransactionType.income:
                buckets[key]["income"] += r.amount
            else:
                buckets[key]["expenses"] += r.amount

        result = []
        for v in sorted(buckets.values(), key=lambda x: x["period"]):
            inc = round(v["income"], 2)
            exp = round(v["expenses"], 2)
            result.append(MonthlyTrend(period=v["period"], income=inc, expenses=exp, net=round(inc - exp, 2)))
        return result

    # ── Top categories ────────────────────────────────────────────────────────

    def get_top_categories(
        self,
        tx_type:   TransactionType = TransactionType.expense,
        top_n:     int = 5,
        date_from: Optional[date] = None,
        date_to:   Optional[date] = None,
    ) -> List[TopCategory]:
        rows = self.session.exec(self._base(date_from, date_to)).all()

        buckets: dict[str, dict] = {}
        for r in rows:
            if r.type != tx_type:
                continue
            if r.category not in buckets:
                buckets[r.category] = {"category": r.category, "total": 0.0, "count": 0}
            buckets[r.category]["total"] += r.amount
            buckets[r.category]["count"] += 1

        sorted_cats = sorted(buckets.values(), key=lambda x: x["total"], reverse=True)
        return [
            TopCategory(category=v["category"], total=round(v["total"], 2), count=v["count"])
            for v in sorted_cats[:top_n]
        ]

    # ── Recent activity ───────────────────────────────────────────────────────

    def get_recent_activity(self, limit: int = 10) -> List[TransactionResponse]:
        rows = self.session.exec(
            select(Transaction)
            .where(Transaction.is_deleted == False)
            .order_by(Transaction.created_at.desc())
            .limit(limit)
        ).all()
        return rows
