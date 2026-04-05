from enum import Enum
from typing import Optional
from datetime import date, datetime
from sqlmodel import SQLModel, Field


class TransactionType(str, Enum):
    income  = "income"
    expense = "expense"


class Transaction(SQLModel, table=True):
    """
    Financial record model.
    The `date` field name cannot use Field(index=True) due to a SQLModel/Pydantic v2
    name-clash with the built-in `date` type — the index is intentionally omitted here
    and can be added via an Alembic migration in production with PostgreSQL.
    Soft-delete: `is_deleted=True` hides records from all queries without losing data.
    """
    __tablename__ = "transactions"

    id:         Optional[int]      = Field(default=None, primary_key=True)
    amount:     float
    type:       TransactionType
    category:   str                = Field(max_length=80, index=True)
    date:       date               # no Field() wrapper — avoids Pydantic v2 type-name clash
    notes:      Optional[str]      = Field(default=None, max_length=500)
    created_by: int                = Field(foreign_key="users.id")
    is_deleted: bool               = Field(default=False)
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)
