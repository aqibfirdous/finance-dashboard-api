from sqlmodel import Session, select
from fastapi import HTTPException, status
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.transaction import TransactionCreate, TransactionUpdate, TransactionFilters, PaginatedTransactions


class TransactionService:
    def __init__(self, session: Session):
        self.session = session

    # ── Base query (excludes soft-deleted) ────────────────────────────────────

    def _active(self):
        return select(Transaction).where(Transaction.is_deleted == False)

    # ── Queries ───────────────────────────────────────────────────────────────

    def get_paginated(self, filters: TransactionFilters) -> PaginatedTransactions:
        query = self._active()

        if filters.type:
            query = query.where(Transaction.type == filters.type)
        if filters.category:
            query = query.where(Transaction.category.ilike(f"%{filters.category}%"))
        if filters.date_from:
            query = query.where(Transaction.date >= filters.date_from)
        if filters.date_to:
            query = query.where(Transaction.date <= filters.date_to)

        # Count before pagination
        total = len(self.session.exec(query).all())

        records = self.session.exec(
            query
            .order_by(Transaction.date.desc(), Transaction.id.desc())
            .offset((filters.page - 1) * filters.page_size)
            .limit(filters.page_size)
        ).all()

        return PaginatedTransactions(
            total=total,
            page=filters.page,
            page_size=filters.page_size,
            pages=max(1, (total + filters.page_size - 1) // filters.page_size),
            data=records,
        )

    def get_by_id(self, tx_id: int) -> Transaction:
        record = self.session.exec(
            self._active().where(Transaction.id == tx_id)
        ).first()
        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Transaction not found")
        return record

    # ── Mutations ─────────────────────────────────────────────────────────────

    def create(self, data: TransactionCreate, creator: User) -> Transaction:
        record = Transaction(**data.model_dump(), created_by=creator.id)
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record

    def update(self, tx_id: int, data: TransactionUpdate) -> Transaction:
        record = self.get_by_id(tx_id)
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(record, field, value)
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record

    def soft_delete(self, tx_id: int) -> None:
        """Mark as deleted — the row is preserved for audit purposes."""
        record = self.get_by_id(tx_id)
        record.is_deleted = True
        self.session.add(record)
        self.session.commit()
