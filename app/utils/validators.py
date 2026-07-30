"""Reusable validation helpers."""


def strip_optional_string(value: str | None) -> str | None:
    """Trim optional string input while preserving null values."""

    if value is None:
        return value

    return value.strip()


def normalize_optional_email(value: str | None) -> str | None:
    """Trim and lowercase optional email input."""

    if value is None:
        return value

    return value.strip().lower()


def validate_password_strength(value: str) -> str:
    """Validate password strength rules used by auth and profile schemas."""

    if not any(char.isupper() for char in value):
        raise ValueError("Password must contain at least one uppercase letter")

    if not any(char.isdigit() for char in value):
        raise ValueError("Password must contain at least one digit")

    return value
