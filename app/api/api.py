from fastapi import APIRouter

from app.core.constants import API_PREFIX, API_VERSION

from app.api.routers import (
    auth,
    profile,
    categories,
    expenses,
)

api_router = APIRouter(prefix=f"{API_PREFIX}/{API_VERSION}")

api_router.include_router(auth.router)
api_router.include_router(profile.router)
api_router.include_router(categories.router)
api_router.include_router(expenses.router)
