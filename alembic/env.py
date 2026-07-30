"""
Alembic environment configuration.

Connects Alembic to our SQLAlchemy models and application settings so that:
- `alembic upgrade head`  applies all pending migrations
- `alembic revision --autogenerate` detects model changes automatically
"""

import logging
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool

from alembic import context

# ------------------------------------------------------------------ #
# Load application settings (DATABASE_URL, etc.)
# ------------------------------------------------------------------ #
# Import settings BEFORE any model imports to ensure .env is loaded
from app.core.config import get_settings

settings = get_settings()

# ------------------------------------------------------------------ #
# Import all models so Alembic can detect them via metadata
# ------------------------------------------------------------------ #
# IMPORTANT: Every model module must be imported here.
# If a model is not imported, Alembic won't know about it and will
# generate incorrect "drop table" migrations.
from app.core.database import Base  # noqa: F401  (registers Base)
from app.models.user import User  # noqa: F401
from app.models.category import Category  # noqa: F401
from app.models.expense import Expense  # noqa: F401

# ------------------------------------------------------------------ #
# Alembic Config object (gives access to alembic.ini values)
# ------------------------------------------------------------------ #
config = context.config

# Inject the DATABASE_URL from application settings into Alembic config
# This overrides the blank sqlalchemy.url in alembic.ini
config.set_main_option("sqlalchemy.url", settings.database_url)

# Set up logging from alembic.ini [loggers] section
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

logger = logging.getLogger("alembic.env")

# Target metadata for autogenerate support
target_metadata = Base.metadata


# ------------------------------------------------------------------ #
# Migration runners
# ------------------------------------------------------------------ #

def run_migrations_offline() -> None:
    """
    Run migrations in 'offline' mode.

    In offline mode Alembic generates SQL scripts without connecting
    to the database — useful for reviewing or applying migrations manually.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Run migrations in 'online' mode (default).

    Creates a real database connection and applies migrations directly.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,  # No pool needed for migration scripts
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,              # Detect column type changes
            compare_server_default=True,    # Detect server default changes
        )

        with context.begin_transaction():
            context.run_migrations()


# ------------------------------------------------------------------ #
# Entry point
# ------------------------------------------------------------------ #
if context.is_offline_mode():
    logger.info("Running migrations in OFFLINE mode")
    run_migrations_offline()
else:
    logger.info("Running migrations in ONLINE mode")
    run_migrations_online()
