#!/bin/sh
set -e

echo "Running database migrations..."
python -m alembic upgrade head

# Always attempt to seed if no data exists
echo "Checking database state..."
python seed.py

echo "Starting uvicorn..."
exec python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
