"""General reusable helpers."""

from typing import Any

from pydantic import BaseModel


def get_update_data(payload: BaseModel) -> dict[str, Any]:
    """Return only fields explicitly provided by a Pydantic update schema."""

    return payload.model_dump(exclude_unset=True)
