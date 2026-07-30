from pydantic import Field, field_validator

from app.core.constants import PASSWORD_MIN_LENGTH, USERNAME_MAX_LENGTH, USERNAME_MIN_LENGTH
from app.schemas.base import APIModel
from app.schemas.user import UserBase
from app.utils.validators import validate_password_strength


class UserCreate(UserBase):
    username: str = Field(..., min_length=USERNAME_MIN_LENGTH, max_length=USERNAME_MAX_LENGTH)
    password: str = Field(..., min_length=PASSWORD_MIN_LENGTH, max_length=100)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return validate_password_strength(value)


class Token(APIModel):
    access_token: str
    token_type: str
    refresh_token: str | None = None


class RefreshTokenRequest(APIModel):
    refresh_token: str
