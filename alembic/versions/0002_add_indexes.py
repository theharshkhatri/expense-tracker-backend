"""Add indexes for searching, sorting, and filtering

Revision ID: 0002
Revises: 0001
Create Date: 2026-07-28

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0002'
down_revision: Union[str, None] = '0001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ------------------------------------------------------------------ #
    # extensions
    # ------------------------------------------------------------------ #
    # Create the pg_trgm extension for fast ILIKE searches
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm;")

    # ------------------------------------------------------------------ #
    # expenses indexes
    # ------------------------------------------------------------------ #
    # Composite index for filtering by user and sorting by created_at (common query pattern)
    op.create_index(
        'idx_expenses_user_id_created_at',
        'expenses',
        ['user_id', sa.text('created_at DESC')],
        unique=False
    )
    
    # Composite index for filtering by user and category
    op.create_index(
        'idx_expenses_user_id_category_id',
        'expenses',
        ['user_id', 'category_id'],
        unique=False
    )

    # Trigram index on title for fast ILIKE searches
    op.execute(
        "CREATE INDEX idx_expenses_title_trgm ON expenses USING gin (title gin_trgm_ops);"
    )
    
    # Trigram index on description for fast ILIKE searches
    op.execute(
        "CREATE INDEX idx_expenses_description_trgm ON expenses USING gin (description gin_trgm_ops);"
    )

    # ------------------------------------------------------------------ #
    # categories indexes
    # ------------------------------------------------------------------ #
    # Index for filtering categories by user
    op.create_index(
        'idx_categories_user_id',
        'categories',
        ['user_id'],
        unique=False
    )


def downgrade() -> None:
    op.drop_index('idx_categories_user_id', table_name='categories')
    
    op.execute("DROP INDEX IF EXISTS idx_expenses_description_trgm;")
    op.execute("DROP INDEX IF EXISTS idx_expenses_title_trgm;")
    
    op.drop_index('idx_expenses_user_id_category_id', table_name='expenses')
    op.drop_index('idx_expenses_user_id_created_at', table_name='expenses')
    
    op.execute("DROP EXTENSION IF EXISTS pg_trgm;")
