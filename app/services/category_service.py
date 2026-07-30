"""Category service layer."""

import logging

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.models import Category, User
from app.schemas import CategoryCreate, CategoryUpdate, MessageResponse
from app.utils import get_update_data

logger = logging.getLogger(__name__)


class CategoryService:
    """Business logic for category operations."""

    @staticmethod
    def create_category(
        db: Session,
        current_user: User,
        payload: CategoryCreate,
    ) -> Category:
        """Create a category for the authenticated user."""

        category = Category(
            name=payload.name,
            user_id=current_user.id,
            description=payload.description,
        )
        db.add(category)

        try:
            db.commit()
            db.refresh(category)

            logger.info(
                "Category created for user_id=%s category_id=%s",
                current_user.id,
                category.id,
            )
            return category

        except IntegrityError:
            db.rollback()
            logger.warning(
                "Duplicate category name for user_id=%s name=%s",
                current_user.id,
                payload.name,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Category with this name already exists",
            )
        except SQLAlchemyError:
            db.rollback()
            logger.exception(
                "Database error while creating category for user_id=%s",
                current_user.id,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error",
            )

    @staticmethod
    def get_categories(db: Session, current_user: User) -> list[Category]:
        """Return all categories owned by the authenticated user."""

        return db.query(Category).filter(Category.user_id == current_user.id).all()

    @staticmethod
    def update_category(
        db: Session,
        current_user: User,
        category_id: int,
        payload: CategoryUpdate,
    ) -> Category:
        """Update a category owned by the authenticated user."""

        category = (
            db.query(Category)
            .filter(Category.id == category_id, Category.user_id == current_user.id)
            .first()
        )
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )

        update_data = get_update_data(payload)
        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No changes provided",
            )

        try:
            new_name = update_data.get("name")
            if new_name is not None and new_name != category.name:
                existing = (
                    db.query(Category)
                    .filter(
                        Category.user_id == current_user.id,
                        Category.name == new_name,
                    )
                    .first()
                )
                if existing and existing.id != category.id:
                    logger.warning(
                        "Duplicate category name attempt for user_id=%s name=%s",
                        current_user.id,
                        new_name,
                    )
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Category with this name already exists",
                    )
                category.name = new_name

            if "description" in update_data:
                category.description = update_data["description"]

            db.commit()
            db.refresh(category)

            logger.info(
                "Category updated for user_id=%s category_id=%s",
                current_user.id,
                category.id,
            )
            return category

        except HTTPException:
            raise
        except IntegrityError:
            db.rollback()
            logger.error(
                "Integrity error while updating category_id=%s for user_id=%s",
                category_id,
                current_user.id,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Update conflicts with existing data",
            )
        except SQLAlchemyError:
            db.rollback()
            logger.exception(
                "Database error while updating category_id=%s for user_id=%s",
                category_id,
                current_user.id,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error",
            )

    @staticmethod
    def delete_category(
        db: Session,
        current_user: User,
        category_id: int,
    ) -> MessageResponse:
        """Delete a category owned by the authenticated user."""

        category = (
            db.query(Category)
            .filter(Category.id == category_id, Category.user_id == current_user.id)
            .first()
        )

        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found",
            )

        try:
            db.delete(category)
            db.commit()

            logger.info(
                "Category deleted for user_id=%s category_id=%s",
                current_user.id,
                category_id,
            )
            return MessageResponse(message="Category deleted successfully")

        except SQLAlchemyError:
            db.rollback()
            logger.exception(
                "Database error while deleting category_id=%s for user_id=%s",
                category_id,
                current_user.id,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error",
            )
