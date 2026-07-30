"""Expense API routes."""

from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models import User
from app.schemas import (
    CategorySummaryResponse,
    ExpenseCreate,
    ExpenseResponse,
    ExpenseSummaryResponse,
    ExpenseUpdate,
    MessageResponse,
    MonthlySummaryResponse,
    PaginatedResponse,
    PaginationParams,
)
from app.services import ExpenseService

router = APIRouter(prefix="/expenses", tags=["Expenses"])


@router.post("/", response_model=ExpenseResponse, status_code=201)
def create_expense(
    expense: ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ExpenseResponse:
    """Create an expense for the authenticated user."""

    return ExpenseService.create_expense(db, current_user, expense)


@router.get("/", response_model=PaginatedResponse[ExpenseResponse])
def get_expenses(
    pagination: PaginationParams = Depends(),
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    q: Optional[str] = Query(None, description="Search in title or description"),
    min_amount: Optional[float] = Query(None, description="Minimum amount"),
    max_amount: Optional[float] = Query(None, description="Maximum amount"),
    start_date: Optional[datetime] = Query(None, description="Start date (YYYY-MM-DD or ISO8601)"),
    end_date: Optional[datetime] = Query(None, description="End date (YYYY-MM-DD or ISO8601)"),
    sort_by: str = Query("created_at", description="Field to sort by (e.g., created_at, amount, title)"),
    order: str = Query("desc", description="Sort order (asc or desc)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> PaginatedResponse[ExpenseResponse]:
    """Get all expenses for current user, with pagination, filtering, searching, and sorting."""

    total, items = ExpenseService.get_expenses(
        db=db,
        current_user=current_user,
        skip=pagination.offset,
        limit=pagination.size,
        category_id=category_id,
        q=q,
        min_amount=min_amount,
        max_amount=max_amount,
        start_date=start_date,
        end_date=end_date,
        sort_by=sort_by,
        order=order,
    )
    
    pages = (total + pagination.size - 1) // pagination.size

    return PaginatedResponse(
        total=total,
        page=pagination.page,
        size=pagination.size,
        items=items,
        pages=pages,
    )


@router.put("/{expense_id}", response_model=ExpenseResponse)
def update_expense(
    expense_id: int,
    updated_data: ExpenseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ExpenseResponse:
    """Update an expense for the authenticated user."""

    return ExpenseService.update_expense(db, current_user, expense_id, updated_data)


@router.delete("/{expense_id}", response_model=MessageResponse)
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MessageResponse:
    """Delete an expense for the authenticated user."""

    return ExpenseService.delete_expense(db, current_user, expense_id)


@router.get("/summary/total", response_model=ExpenseSummaryResponse)
def get_total_expenses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ExpenseSummaryResponse:
    """Get total expenses for current user."""

    return ExpenseService.get_total_expenses(db, current_user)


@router.get("/summary/monthly", response_model=List[MonthlySummaryResponse])
def get_monthly_expenses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[MonthlySummaryResponse]:
    """Get monthly expense summary for current user."""

    return ExpenseService.get_monthly_summary(db, current_user)


@router.get("/summary/by-category", response_model=List[CategorySummaryResponse])
def get_expenses_by_category(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[CategorySummaryResponse]:
    """Get expenses grouped by category for current user."""

    return ExpenseService.get_category_summary(db, current_user)
