from fastapi import APIRouter, Depends, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.rate_limit import limiter
from app.schemas import MessageResponse, RefreshTokenRequest, Token, UserCreate, UserResponse
from app.services import AuthService

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201,
)
@limiter.limit("5/minute")
def register(
    request: Request,
    payload: UserCreate,
    db: Session = Depends(get_db),
):
    return AuthService.register_user(db, payload)


@router.post(
    "/login",
    response_model=Token,
)
@limiter.limit("5/minute")
def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    return AuthService.login_user(
        db=db,
        email=form_data.username,
        password=form_data.password,
    )


@router.post(
    "/refresh",
    response_model=Token,
)
def refresh_token(
    payload: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    return AuthService.refresh_access_token(
        db=db,
        refresh_token=payload.refresh_token,
    )


@router.post(
    "/logout",
    response_model=MessageResponse,
)
def logout(
    payload: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    return AuthService.logout_user(
        db=db,
        refresh_token=payload.refresh_token,
    )