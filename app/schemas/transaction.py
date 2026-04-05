from pydantic import BaseModel, field_validator
from typing import Optional, List
from datetime import date, datetime
from app.models.transaction import TransactionType


class TransactionCreate(BaseModel):
    amount:   float
    type:     TransactionType
    category: str
    date:     date
    notes:    Optional[str] = None

    @field_validator("amount")
    @classmethod
    def amount_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("Amount must be greater than zero")
        return round(v, 2)

    @field_validator("category")
    @classmethod
    def category_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Category cannot be empty")
        return v


class TransactionUpdate(BaseModel):
    amount:   Optional[float]           = None
    type:     Optional[TransactionType] = None
    category: Optional[str]             = None
    date:     Optional[date]            = None
    notes:    Optional[str]             = None

    @field_validator("amount")
    @classmethod
    def amount_positive(cls, v: Optional[float]) -> Optional[float]:
        if v is not None:
            if v <= 0:
                raise ValueError("Amount must be greater than zero")
            return round(v, 2)
        return v

    @field_validator("category")
    @classmethod
    def category_not_empty(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("Category cannot be empty")
        return v


class TransactionResponse(BaseModel):
    id:         int
    amount:     float
    type:       TransactionType
    category:   str
    date:       date
    notes:      Optional[str]
    created_by: int
    is_deleted: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TransactionFilters(BaseModel):
    """Encapsulates all query-level filters — keeps router signatures clean."""
    type:      Optional[TransactionType] = None
    category:  Optional[str]             = None
    date_from: Optional[date]            = None
    date_to:   Optional[date]            = None
    page:      int = 1
    page_size: int = 20


class PaginatedTransactions(BaseModel):
    total:     int
    page:      int
    page_size: int
    pages:     int
    data:      List[TransactionResponse]
