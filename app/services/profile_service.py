"""Profile service layer."""

import logging
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models import Category, Expense, User
from app.schemas import (
    DeleteAccountRequest,
    MessageResponse,
    PasswordChangeRequest,
    ProfileUpdateRequest,
    UserStatsResponse,
)

logger = logging.getLogger(__name__)


class ProfileService:
    """Business logic for authenticated user profile operations."""

    @staticmethod
    def get_profile(current_user: User) -> User:
        """Return the authenticated user's profile."""

        return current_user

    @staticmethod
    def update_profile(
        db: Session,
        current_user: User,
        payload: ProfileUpdateRequest,
    ) -> User:
        """Update username and/or email for the authenticated user."""

        new_username: Optional[str] = payload.username
        new_email: Optional[str] = payload.email

        changes: dict[str, str] = {}
        if new_username is not None and new_username != current_user.username:
            changes["username"] = new_username

        current_email = (current_user.email or "").lower()
        if new_email is not None and new_email != current_email:
            changes["email"] = new_email

        if not changes:
            logger.warning("No changes provided for update_profile user_id=%s", current_user.id)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No changes provided",
            )

        try:
            if "username" in changes:
                existing = (
                    db.query(User)
                    .filter(User.username == changes["username"])
                    .first()
                )
                if existing and existing.id != current_user.id:
                    logger.warning(
                        "Duplicate username attempt for user_id=%s username=%s",
                        current_user.id,
                        changes["username"],
                    )
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Username already exists",
                    )

            if "email" in changes:
                existing = db.query(User).filter(User.email == changes["email"]).first()
                if existing and existing.id != current_user.id:
                    logger.warning(
                        "Duplicate email attempt for user_id=%s email=%s",
                        current_user.id,
                        changes["email"],
                    )
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Email already exists",
                    )

            if "username" in changes:
                current_user.username = changes["username"]
            if "email" in changes:
                current_user.email = changes["email"]

            db.commit()
            db.refresh(current_user)

            logger.info("Profile updated for user_id=%s", current_user.id)
            return current_user

        except HTTPException:
            raise
        except IntegrityError:
            db.rollback()
            logger.error(
                "Integrity error while updating profile for user_id=%s",
                current_user.id,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Update conflicts with existing data",
            )
        except SQLAlchemyError:
            db.rollback()
            logger.exception(
                "Database error while updating profile for user_id=%s",
                current_user.id,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error",
            )

    @staticmethod
    def change_password(
        db: Session,
        current_user: User,
        payload: PasswordChangeRequest,
    ) -> MessageResponse:
        """Change password after verifying the current password."""

        if not verify_password(payload.current_password, current_user.hashed_password):
            logger.warning(
                "Failed password verification for user_id=%s",
                current_user.id,
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid current password",
            )

        if payload.new_password != payload.confirm_password:
            logger.warning("Password confirmation mismatch for user_id=%s", current_user.id)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password and confirm password do not match",
            )

        if payload.new_password == payload.current_password:
            logger.warning("Attempt to reuse current password for user_id=%s", current_user.id)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password must be different from the current password",
            )

        try:
            current_user.hashed_password = hash_password(payload.new_password)
            db.commit()
            db.refresh(current_user)

            logger.info("Password changed for user_id=%s", current_user.id)
            return MessageResponse(message="Password updated successfully")

        except IntegrityError:
            db.rollback()
            logger.error(
                "Integrity error while changing password for user_id=%s",
                current_user.id,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Password update conflict",
            )
        except SQLAlchemyError:
            db.rollback()
            logger.exception(
                "Database error while changing password for user_id=%s",
                current_user.id,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error",
            )

    @staticmethod
    def delete_account(
        db: Session,
        current_user: User,
        payload: DeleteAccountRequest,
    ) -> MessageResponse:
        """Delete the authenticated user's account after password verification."""

        if not verify_password(payload.password, current_user.hashed_password):
            logger.warning(
                "Failed delete account password verification for user_id=%s",
                current_user.id,
            )
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid password",
            )

        try:
            db.delete(current_user)
            db.commit()

            logger.info("Account deleted for user_id=%s", current_user.id)
            return MessageResponse(message="Account deleted successfully")

        except SQLAlchemyError:
            db.rollback()
            logger.exception(
                "Database error while deleting account for user_id=%s",
                current_user.id,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error",
            )

    @staticmethod
    def get_stats(db: Session, current_user: User) -> UserStatsResponse:
        """Return aggregate statistics for the authenticated user."""

        total_categories = (
            db.query(func.count(Category.id))
            .filter(Category.user_id == current_user.id)
            .scalar()
            or 0
        )
        total_transactions = (
            db.query(func.count(Expense.id))
            .filter(Expense.user_id == current_user.id)
            .scalar()
            or 0
        )
        total_expenses = (
            db.query(func.sum(Expense.amount))
            .filter(Expense.user_id == current_user.id)
            .scalar()
            or 0.0
        )

        return UserStatsResponse(
            total_categories=int(total_categories),
            total_transactions=int(total_transactions),
            total_expenses=float(total_expenses),
            account_created=current_user.created_at,
        )
