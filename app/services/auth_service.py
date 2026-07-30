"""
Authentication Service

Contains all authentication-related business logic.

Responsibilities:
- User Registration
- User Login
"""

import logging

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.constants import TOKEN_TYPE
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_token,
    verify_password,
    verify_refresh_token_payload,
)
from app.models import RefreshToken, User
from app.schemas import MessageResponse, Token, UserCreate

logger = logging.getLogger(__name__)


class AuthService:
    """Business logic for authentication."""

    @staticmethod
    def register_user(
        db: Session,
        payload: UserCreate,
    ) -> User:
        """
        Register a new user.

        Args:
            db: Database session
            payload: User registration data

        Returns:
            User

        Raises:
            HTTPException
        """

        existing_email = (
            db.query(User)
            .filter(User.email == payload.email)
            .first()
        )

        if existing_email:
            logger.warning(
                "Registration failed. Email already exists: %s",
                payload.email,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )

        existing_username = (
            db.query(User)
            .filter(User.username == payload.username)
            .first()
        )

        if existing_username:
            logger.warning(
                "Registration failed. Username already exists: %s",
                payload.username,
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already registered",
            )

        user = User(
            username=payload.username,
            email=payload.email,
            hashed_password=hash_password(payload.password),
        )

        db.add(user)

        try:
            db.commit()
            db.refresh(user)

            logger.info(
                "User registered successfully: %s",
                user.email,
            )

            return user

        except IntegrityError:

            db.rollback()

            logger.exception(
                "IntegrityError while registering user."
            )

            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email or username already exists",
            )

        except SQLAlchemyError:

            db.rollback()

            logger.exception(
                "Database error while registering user."
            )

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Internal server error",
            )

    @staticmethod
    def login_user(
        db: Session,
        email: str,
        password: str,
    ) -> Token:
        """
        Authenticate a user.

        Args:
            db: Database session
            email: User email
            password: Plain password

        Returns:
            JWT Token
        """

        user = (
            db.query(User)
            .filter(User.email == email)
            .first()
        )

        if not user:

            logger.warning(
                "Login failed. User not found: %s",
                email,
            )

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
            )

        if not verify_password(
            password,
            user.hashed_password,
        ):

            logger.warning(
                "Invalid password for user: %s",
                email,
            )

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
            )

        access_token = create_access_token({"sub": user.email})
        refresh_token_str = create_refresh_token({"sub": user.email})
        
        # Parse expiration from the created token
        payload = verify_refresh_token_payload(refresh_token_str)
        expires_at = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
        
        # Store refresh token hash in DB
        db_token = RefreshToken(
            user_id=user.id,
            token_hash=hash_token(refresh_token_str),
            expires_at=expires_at,
        )
        db.add(db_token)
        db.commit()

        logger.info(
            "User logged in successfully: %s",
            user.email,
        )

        return Token(
            access_token=access_token,
            token_type=TOKEN_TYPE,
            refresh_token=refresh_token_str,
        )

    @staticmethod
    def refresh_access_token(db: Session, refresh_token: str) -> Token:
        """
        Validate refresh token and issue a new access token.
        """
        payload = verify_refresh_token_payload(refresh_token)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token",
            )
            
        email = payload.get("sub")
        if not email:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
            )
            
        user = db.query(User).filter(User.email == email).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
            )
            
        # Check if token is in DB and not revoked
        token_hash = hash_token(refresh_token)
        db_token = (
            db.query(RefreshToken)
            .filter(RefreshToken.token_hash == token_hash)
            .first()
        )
        
        if not db_token or db_token.revoked:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token is invalid or has been revoked",
            )
            
        # Issue new access token
        access_token = create_access_token({"sub": user.email})
        
        return Token(
            access_token=access_token,
            token_type=TOKEN_TYPE,
            refresh_token=refresh_token, # Send back the same valid refresh token
        )
        
    @staticmethod
    def logout_user(db: Session, refresh_token: str) -> MessageResponse:
        """
        Revoke a refresh token.
        """
        token_hash = hash_token(refresh_token)
        db_token = (
            db.query(RefreshToken)
            .filter(RefreshToken.token_hash == token_hash)
            .first()
        )
        
        if db_token:
            db_token.revoked = True
            db.commit()
            logger.info("Refresh token revoked for user_id=%s", db_token.user_id)
            
        return MessageResponse(message="Logged out successfully")
