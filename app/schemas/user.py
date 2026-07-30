from datetime import datetime
from typing import Optional

from pydantic import EmailStr, Field

from app.core.constants import USERNAME_MAX_LENGTH, USERNAME_MIN_LENGTH
from app.schemas.base import APIModel


class UserBase(APIModel):
    username: str = Field(..., min_length=USERNAME_MIN_LENGTH, max_length=USERNAME_MAX_LENGTH)
    email: EmailStr


class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime]
