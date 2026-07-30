"""Profile API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.core.database import get_db
from app.models import User
from app.schemas import (
    DeleteAccountRequest,
    MessageResponse,
    PasswordChangeRequest,
    ProfileUpdateRequest,
    UserResponse,
    UserStatsResponse,
)
from app.services import ProfileService

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("/", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)) -> UserResponse:
    """Return the authenticated user's profile."""

    return ProfileService.get_profile(current_user)


@router.put("/", response_model=UserResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """Update username and/or email for the authenticated user."""

    return ProfileService.update_profile(db, current_user, payload)


@router.put("/password", response_model=MessageResponse)
def change_password(
    payload: PasswordChangeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MessageResponse:
    """Change password for the authenticated user."""

    return ProfileService.change_password(db, current_user, payload)


@router.delete("/", response_model=MessageResponse)
def delete_account(
    payload: DeleteAccountRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> MessageResponse:
    """Delete the authenticated user's account."""

    return ProfileService.delete_account(db, current_user, payload)


@router.get("/stats", response_model=UserStatsResponse)
def get_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserStatsResponse:
    """Return aggregated statistics for the authenticated user."""

    return ProfileService.get_stats(db, current_user)
