#!/bin/sh
set -e

echo "Running database migrations..."
python -m alembic upgrade head

if [ "$SEED_DEMO_DATA" = "true" ]; then
    echo "Checking database state for demo seed..."
    python seed.py
else
    echo "Skipping demo seed. Set SEED_DEMO_DATA=true to enable it."
fi

echo "Starting uvicorn..."
exec python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
