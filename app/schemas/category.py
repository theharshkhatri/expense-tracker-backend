from typing import Optional

from pydantic import Field

from app.core.constants import CATEGORY_NAME_MAX_LENGTH, DESCRIPTION_MAX_LENGTH
from app.schemas.base import APIModel


class CategoryCreate(APIModel):
    name: str = Field(..., min_length=1, max_length=CATEGORY_NAME_MAX_LENGTH)
    description: Optional[str] = Field(None, max_length=DESCRIPTION_MAX_LENGTH)


class CategoryResponse(APIModel):
    id: int
    name: str
    description: Optional[str]


class CategoryUpdate(APIModel):
    name: Optional[str] = Field(None, min_length=1, max_length=CATEGORY_NAME_MAX_LENGTH)
    description: Optional[str] = Field(None, max_length=DESCRIPTION_MAX_LENGTH)
