from datetime import datetime
from typing import Optional

from pydantic import EmailStr, Field, field_validator, model_validator

from app.core.constants import PASSWORD_MIN_LENGTH, USERNAME_MAX_LENGTH, USERNAME_MIN_LENGTH
from app.schemas.base import APIModel
from app.schemas.user import UserResponse
from app.utils.validators import normalize_optional_email, strip_optional_string
from app.utils.validators import validate_password_strength


class ProfileResponse(UserResponse):
    """Alias for user response used for profile endpoints."""


class ProfileUpdateRequest(APIModel):
    username: Optional[str] = Field(
        None,
        min_length=USERNAME_MIN_LENGTH,
        max_length=USERNAME_MAX_LENGTH,
    )
    email: Optional[EmailStr] = None

    @field_validator("username", mode="before")
    @classmethod
    def strip_username(cls, value: str | None) -> str | None:
        return strip_optional_string(value)

    @field_validator("email", mode="before")
    @classmethod
    def normalize_email(cls, value: str | None) -> str | None:
        return normalize_optional_email(value)

    @model_validator(mode="after")
    def at_least_one_field(self) -> "ProfileUpdateRequest":
        if self.username is None and self.email is None:
            raise ValueError("At least one field (username or email) must be provided")
        return self


class PasswordChangeRequest(APIModel):
    current_password: str = Field(..., min_length=PASSWORD_MIN_LENGTH, max_length=128)
    new_password: str = Field(..., min_length=PASSWORD_MIN_LENGTH, max_length=128)
    confirm_password: str = Field(..., min_length=PASSWORD_MIN_LENGTH, max_length=128)

    @field_validator("new_password", "confirm_password")
    @classmethod
    def validate_new_password(cls, value: str) -> str:
        return validate_password_strength(value)


class DeleteAccountRequest(APIModel):
    password: str = Field(..., min_length=PASSWORD_MIN_LENGTH, max_length=128)


class UserStatsResponse(APIModel):
    total_categories: int
    total_transactions: int
    total_expenses: float
    account_created: datetime
