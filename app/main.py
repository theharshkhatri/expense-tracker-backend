from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.api.api import api_router
from app.api.routers import health
from app.core.config import ALLOWED_ORIGINS
from app.core.database import engine
from app.core.logging import configure_logging
from app.core.rate_limit import limiter
from app.exceptions import register_exception_handlers
from app.middleware import RequestLoggerMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.models import Base

configure_logging()


# Initialize FastAPI app
app = FastAPI(
    title="Expense Tracker API",
    description="Backend API for expense tracking with categories and monthly analytics",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Configure CORS & Security
app.add_middleware(RequestLoggerMiddleware)
app.add_middleware(SecurityHeadersMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(api_router)
register_exception_handlers(app)

# Instrument Prometheus metrics
Instrumentator().instrument(app).expose(app)



