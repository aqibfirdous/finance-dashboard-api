from fastapi import APIRouter, Depends, Query, status
from sqlmodel import Session
from typing import Optional
from datetime import date
from app.database import get_session
from app.schemas.transaction import (
    TransactionCreate, TransactionUpdate,
    TransactionResponse, TransactionFilters, PaginatedTransactions,
)
from app.models.transaction import TransactionType
from app.models.user import User
from app.services.transaction_service import TransactionService
from app.core.dependencies import get_current_user
from app.core.access_control import require_admin

router = APIRouter(prefix="/transactions", tags=["Transactions"])


@router.get(
    "/",
    response_model=PaginatedTransactions,
    summary="List transactions with optional filters [All roles]",
)
def list_transactions(
    type:      Optional[TransactionType] = Query(None, description="Filter: income | expense"),
    category:  Optional[str]             = Query(None, description="Partial category search"),
    date_from: Optional[date]            = Query(None, description="Start date (YYYY-MM-DD)"),
    date_to:   Optional[date]            = Query(None, description="End date (YYYY-MM-DD)"),
    page:      int                       = Query(1,  ge=1),
    page_size: int                       = Query(20, ge=1, le=100),
    session:      Session = Depends(get_session),
    current_user: User    = Depends(get_current_user),
):
    filters = TransactionFilters(
        type=type, category=category,
        date_from=date_from, date_to=date_to,
        page=page, page_size=page_size,
    )
    return TransactionService(session).get_paginated(filters)


@router.get(
    "/{transaction_id}",
    response_model=TransactionResponse,
    summary="Get a single transaction by ID [All roles]",
)
def get_transaction(
    transaction_id: int,
    session:      Session = Depends(get_session),
    current_user: User    = Depends(get_current_user),
):
    return TransactionService(session).get_by_id(transaction_id)


@router.post(
    "/",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new transaction [Admin]",
)
def create_transaction(
    data: TransactionCreate,
    session:      Session = Depends(get_session),
    current_user: User    = Depends(get_current_user),
):
    require_admin(current_user)
    return TransactionService(session).create(data, creator=current_user)


@router.patch(
    "/{transaction_id}",
    response_model=TransactionResponse,
    summary="Update a transaction [Admin]",
)
def update_transaction(
    transaction_id: int,
    data: TransactionUpdate,
    session:      Session = Depends(get_session),
    current_user: User    = Depends(get_current_user),
):
    require_admin(current_user)
    return TransactionService(session).update(transaction_id, data)


@router.delete(
    "/{transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Soft-delete a transaction [Admin]",
    description="Marks the record as deleted. The row is preserved in the DB for auditing.",
)
def delete_transaction(
    transaction_id: int,
    session:      Session = Depends(get_session),
    current_user: User    = Depends(get_current_user),
):
    require_admin(current_user)
    TransactionService(session).soft_delete(transaction_id)
