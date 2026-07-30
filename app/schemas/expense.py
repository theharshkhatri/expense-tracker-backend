from datetime import datetime
from typing import Optional

from pydantic import Field

from app.core.constants import DESCRIPTION_MAX_LENGTH
from app.schemas.base import APIModel


class ExpenseCreate(APIModel):
    title: str = Field(..., min_length=1, max_length=200)
    category_id: int
    amount: float = Field(..., gt=0)
    description: Optional[str] = Field(None, max_length=DESCRIPTION_MAX_LENGTH)


class ExpenseResponse(APIModel):
    id: int
    title: str
    category_id: int
    amount: float
    description: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]


class ExpenseUpdate(APIModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    category_id: Optional[int] = None
    amount: Optional[float] = Field(None, gt=0)
    description: Optional[str] = Field(None, max_length=DESCRIPTION_MAX_LENGTH)


class ExpenseSummaryResponse(APIModel):
    total_expenses: float


class MonthlySummaryResponse(APIModel):
    year: int
    month: int
    total: float


class CategorySummaryResponse(APIModel):
    category: str
    total: float
