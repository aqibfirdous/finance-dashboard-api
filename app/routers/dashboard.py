from fastapi import APIRouter, Depends, Query
from sqlmodel import Session
from typing import Optional, List
from datetime import date
from app.database import get_session
from app.models.transaction import TransactionType
from app.models.user import User
from app.services.dashboard_service import DashboardService
from app.schemas.dashboard import SummaryResponse, CategoryTotal, MonthlyTrend, TopCategory
from app.schemas.transaction import TransactionResponse
from app.core.dependencies import get_current_user
from app.core.access_control import require_analyst

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

# Shared date-range params used across multiple endpoints
_date_params = {
    "date_from": Query(None, description="Start date (YYYY-MM-DD)"),
    "date_to":   Query(None, description="End date (YYYY-MM-DD)"),
}


@router.get(
    "/summary",
    response_model=SummaryResponse,
    summary="Total income, expenses, net balance [All roles]",
)
def summary(
    date_from: Optional[date] = Query(None),
    date_to:   Optional[date] = Query(None),
    session:      Session = Depends(get_session),
    current_user: User    = Depends(get_current_user),
):
    return DashboardService(session).get_summary(date_from, date_to)


@router.get(
    "/recent-activity",
    response_model=List[TransactionResponse],
    summary="Most recently created transactions [All roles]",
)
def recent_activity(
    limit: int = Query(10, ge=1, le=50),
    session:      Session = Depends(get_session),
    current_user: User    = Depends(get_current_user),
):
    return DashboardService(session).get_recent_activity(limit)


@router.get(
    "/category-breakdown",
    response_model=List[CategoryTotal],
    summary="Totals grouped by category and type [Analyst + Admin]",
)
def category_breakdown(
    type:      Optional[TransactionType] = Query(None),
    date_from: Optional[date]            = Query(None),
    date_to:   Optional[date]            = Query(None),
    session:      Session = Depends(get_session),
    current_user: User    = Depends(get_current_user),
):
    require_analyst(current_user)
    return DashboardService(session).get_category_breakdown(type, date_from, date_to)


@router.get(
    "/monthly-trends",
    response_model=List[MonthlyTrend],
    summary="Month-by-month income vs expenses [Analyst + Admin]",
)
def monthly_trends(
    year: Optional[int] = Query(None, description="Filter to a specific year, e.g. 2025"),
    session:      Session = Depends(get_session),
    current_user: User    = Depends(get_current_user),
):
    require_analyst(current_user)
    return DashboardService(session).get_monthly_trends(year)


@router.get(
    "/top-categories",
    response_model=List[TopCategory],
    summary="Top N categories by total amount [Analyst + Admin]",
)
def top_categories(
    type:      TransactionType = Query(TransactionType.expense),
    top_n:     int             = Query(5, ge=1, le=20),
    date_from: Optional[date]  = Query(None),
    date_to:   Optional[date]  = Query(None),
    session:      Session = Depends(get_session),
    current_user: User    = Depends(get_current_user),
):
    require_analyst(current_user)
    return DashboardService(session).get_top_categories(type, top_n, date_from, date_to)
