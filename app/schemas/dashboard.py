from pydantic import BaseModel
from typing import List


class SummaryResponse(BaseModel):
    total_income:      float
    total_expenses:    float
    net_balance:       float
    transaction_count: int


class CategoryTotal(BaseModel):
    category: str
    type:     str
    total:    float
    count:    int


class MonthlyTrend(BaseModel):
    period:   str     # "YYYY-MM"
    income:   float
    expenses: float
    net:      float


class TopCategory(BaseModel):
    category: str
    total:    float
    count:    int
