"""
Database engine, session factory, and FastAPI dependency.

Production configuration:
- QueuePool with tuned pool_size, max_overflow, and pool_timeout
- pool_pre_ping=True to detect stale connections before use
- Connection recycling to prevent long-lived idle connections
"""

from collections.abc import Generator

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session, declarative_base, sessionmaker
from sqlalchemy.pool import NullPool, QueuePool

from app.core.config import get_settings

settings = get_settings()

# ------------------------------------------------------------------ #
# Engine Configuration
# ------------------------------------------------------------------ #
# Use NullPool for testing environments (each connection is fresh)
# Use QueuePool for development / production (connection reuse)

_POOL_CONFIG = {
    "poolclass": QueuePool,
    "pool_size": 10,           # Maintained persistent connections
    "max_overflow": 20,        # Extra connections under peak load
    "pool_timeout": 30,        # Seconds to wait for a connection from pool
    "pool_recycle": 1800,      # Recycle connections every 30 minutes
    "pool_pre_ping": True,     # Validate connection health before use
}

engine = create_engine(
    settings.database_url,
    **_POOL_CONFIG,
    # Echo SQL statements in DEBUG mode only
    echo=settings.debug,
)

# ------------------------------------------------------------------ #
# Session Factory
# ------------------------------------------------------------------ #
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    expire_on_commit=False,  # Avoid lazy-loading pitfalls after commit
)

# ------------------------------------------------------------------ #
# Declarative Base (shared by all models)
# ------------------------------------------------------------------ #
Base = declarative_base()


# ------------------------------------------------------------------ #
# FastAPI Dependency
# ------------------------------------------------------------------ #
def get_db() -> Generator[Session, None, None]:
    """
    Yield a database session and ensure it is closed after the request.

    Usage:
        db: Session = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
