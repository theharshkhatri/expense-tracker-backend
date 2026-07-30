import time
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Dict, Any

from app.core.database import get_db
from app.core.cache import redis_client

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/")
def liveness() -> Dict[str, Any]:
    """Basic liveness check — indicates the application is running."""
    return {
        "status": "healthy",
        "timestamp": int(time.time())
    }


@router.get("/ready")
def readiness(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """
    Readiness check — indicates the app is ready to accept traffic.
    Checks connections to database and cache.
    """
    db_status = "ok"
    redis_status = "ok"
    status_code = 200

    # Check Database
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "unreachable"
        status_code = 503

    # Check Redis
    if redis_client:
        try:
            redis_client.ping()
        except Exception:
            redis_status = "unreachable"
            # We don't fail readiness for Redis, it gracefully degrades
            # but we still report it in the health payload

    overall_status = "ready" if db_status == "ok" else "not_ready"

    return {
        "status": overall_status,
        "database": db_status,
        "redis": redis_status if redis_client else "not_configured",
        "timestamp": int(time.time())
    }
