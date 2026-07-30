"""Base schema primitives."""

from pydantic import BaseModel, ConfigDict


class APIModel(BaseModel):
    """Base schema configured for SQLAlchemy ORM responses."""

    model_config = ConfigDict(from_attributes=True)
