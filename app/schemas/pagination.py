from typing import Generic, TypeVar, Optional
from pydantic import Field, BaseModel
from app.schemas.base import APIModel
from app.core.constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE

T = TypeVar("T")


class PaginatedResponse(APIModel, Generic[T]):
    """Generic schema for paginated list responses."""
    
    total: int = Field(description="Total number of items matching the query")
    page: int = Field(description="Current page number")
    size: int = Field(description="Number of items per page")
    items: list[T] = Field(description="List of items for the current page")
    pages: int = Field(description="Total number of pages")


class PaginationParams(BaseModel):
    """Common pagination query parameters."""
    
    page: int = Field(1, ge=1, description="Page number (1-indexed)")
    size: int = Field(
        DEFAULT_PAGE_SIZE, 
        ge=1, 
        le=MAX_PAGE_SIZE, 
        description="Number of items per page"
    )
    
    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size
