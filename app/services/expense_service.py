"""Expense service layer."""

from typing import Optional

from datetime import datetime
from typing import Optional

from fastapi import HTTPException
from sqlalchemy import extract, func, or_
from sqlalchemy.orm import Session

from app.core.cache import delete_pattern, get_cache, set_cache
from app.models import Category, Expense, User
from app.schemas import (
    CategorySummaryResponse,
    ExpenseCreate,
    ExpenseSummaryResponse,
    ExpenseUpdate,
    MessageResponse,
    MonthlySummaryResponse,
)
from app.utils import get_update_data


class ExpenseService:
    """Business logic for expense operations and dashboard summaries."""

    @staticmethod
    def create_expense(
        db: Session,
        current_user: User,
        payload: ExpenseCreate,
    ) -> Expense:
        """Create an expense for the authenticated user."""

        category = (
            db.query(Category)
            .filter(
                Category.id == payload.category_id,
                Category.user_id == current_user.id,
            )
            .first()
        )

        if not category:
            raise HTTPException(status_code=404, detail="Category not found")

        expense = Expense(
            title=payload.title,
            amount=payload.amount,
            description=payload.description,
            category_id=payload.category_id,
            user_id=current_user.id,
        )
        db.add(expense)
        db.commit()
        db.refresh(expense)

        # Invalidate cache
        delete_pattern(f"expenses:user:{current_user.id}:summary:*")

        return expense

    @staticmethod
    def get_expenses(
        db: Session,
        current_user: User,
        skip: int = 0,
        limit: int = 20,
        category_id: Optional[int] = None,
        q: Optional[str] = None,
        min_amount: Optional[float] = None,
        max_amount: Optional[float] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        sort_by: str = "created_at",
        order: str = "desc",
    ) -> tuple[int, list[Expense]]:
        """Return total count and expenses for the authenticated user, filtered and paginated."""

        query = db.query(Expense).filter(Expense.user_id == current_user.id)

        if category_id is not None:
            query = query.filter(Expense.category_id == category_id)
            
        if q:
            search_term = f"%{q}%"
            query = query.filter(
                or_(
                    Expense.title.ilike(search_term),
                    Expense.description.ilike(search_term),
                )
            )
            
        if min_amount is not None:
            query = query.filter(Expense.amount >= min_amount)
            
        if max_amount is not None:
            query = query.filter(Expense.amount <= max_amount)
            
        if start_date:
            query = query.filter(Expense.created_at >= start_date)
            
        if end_date:
            query = query.filter(Expense.created_at <= end_date)
            
        # Get total count before pagination
        total = query.count()
        
        # Sorting
        sort_column = getattr(Expense, sort_by, Expense.created_at)
        if order.lower() == "asc":
            query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(sort_column.desc())

        items = query.offset(skip).limit(limit).all()
        return total, items

    @staticmethod
    def update_expense(
        db: Session,
        current_user: User,
        expense_id: int,
        payload: ExpenseUpdate,
    ) -> Expense:
        """Update an expense owned by the authenticated user."""

        expense = (
            db.query(Expense)
            .filter(Expense.id == expense_id, Expense.user_id == current_user.id)
            .first()
        )

        if not expense:
            raise HTTPException(status_code=404, detail="Expense not found")

        update_data = get_update_data(payload)
        for key, value in update_data.items():
            setattr(expense, key, value)

        db.commit()
        db.refresh(expense)

        # Invalidate cache
        delete_pattern(f"expenses:user:{current_user.id}:summary:*")

        return expense

    @staticmethod
    def delete_expense(
        db: Session,
        current_user: User,
        expense_id: int,
    ) -> MessageResponse:
        """Delete an expense owned by the authenticated user."""

        expense = (
            db.query(Expense)
            .filter(Expense.id == expense_id, Expense.user_id == current_user.id)
            .first()
        )

        if not expense:
            raise HTTPException(status_code=404, detail="Expense not found")

        db.delete(expense)
        db.commit()

        # Invalidate cache
        delete_pattern(f"expenses:user:{current_user.id}:summary:*")

        return MessageResponse(message="Expense deleted successfully")

    @staticmethod
    def get_total_expenses(db: Session, current_user: User) -> ExpenseSummaryResponse:
        """Return total expenses for the authenticated user."""

        cache_key = f"expenses:user:{current_user.id}:summary:total"
        cached_data = get_cache(cache_key)
        if cached_data:
            return ExpenseSummaryResponse(**cached_data)

        total = (
            db.query(func.sum(Expense.amount))
            .filter(Expense.user_id == current_user.id)
            .scalar()
        )

        response = ExpenseSummaryResponse(total_expenses=total or 0)
        set_cache(cache_key, response, ttl=300)
        return response

    @staticmethod
    def get_monthly_summary(
        db: Session,
        current_user: User,
    ) -> list[MonthlySummaryResponse]:
        """Return expenses grouped by year and month."""

        cache_key = f"expenses:user:{current_user.id}:summary:monthly"
        cached_data = get_cache(cache_key)
        if cached_data:
            return [MonthlySummaryResponse(**item) for item in cached_data]

        results = (
            db.query(
                extract("year", Expense.created_at).label("year"),
                extract("month", Expense.created_at).label("month"),
                func.sum(Expense.amount).label("total"),
            )
            .filter(Expense.user_id == current_user.id)
            .group_by("year", "month")
            .order_by("year", "month")
            .all()
        )

        response = [
            MonthlySummaryResponse(
                year=int(row.year),
                month=int(row.month),
                total=float(row.total),
            )
            for row in results
        ]
        set_cache(cache_key, response, ttl=300)
        return response

    @staticmethod
    def get_category_summary(
        db: Session,
        current_user: User,
    ) -> list[CategorySummaryResponse]:
        """Return expenses grouped by category."""

        cache_key = f"expenses:user:{current_user.id}:summary:category"
        cached_data = get_cache(cache_key)
        if cached_data:
            return [CategorySummaryResponse(**item) for item in cached_data]

        results = (
            db.query(Category.name, func.sum(Expense.amount).label("total"))
            .join(Expense, Expense.category_id == Category.id)
            .filter(Expense.user_id == current_user.id)
            .group_by(Category.name)
            .all()
        )

        response = [
            CategorySummaryResponse(category=row.name, total=float(row.total))
            for row in results
        ]
        set_cache(cache_key, response, ttl=300)
        return response
