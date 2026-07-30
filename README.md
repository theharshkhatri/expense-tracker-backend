# Expense Tracker Backend

Production-oriented FastAPI backend for personal expense tracking. The API supports JWT authentication, refresh-token sessions, user profiles, category management, expense CRUD, filtering, summaries, health checks, Redis-backed infrastructure support, Prometheus metrics, and Alembic database migrations.

## Tech Stack

| Area | Technology |
| --- | --- |
| API framework | FastAPI, Starlette, Uvicorn |
| Database | PostgreSQL, SQLAlchemy 2, Alembic |
| Cache / infra | Redis |
| Validation | Pydantic 2, pydantic-settings |
| Auth | JWT with python-jose, passlib, bcrypt |
| Observability | Prometheus FastAPI Instrumentator, structured logging |
| Quality | pytest, pytest-asyncio, pytest-cov |
| Deployment | Docker, Docker Compose, GitHub Actions |

## Features

- User registration and login with access and refresh tokens.
- Refresh-token logout and token rotation support.
- Authenticated profile management.
- Category CRUD scoped to the current user.
- Expense CRUD scoped to the current user.
- Expense pagination, search, filtering, and sorting.
- Expense summaries by total, month, and category.
- Request logging, security headers, CORS configuration, and rate limiting.
- Health and readiness endpoints for deployment checks.
- Prometheus metrics exposed by the FastAPI app.
- Dockerized PostgreSQL, Redis, and API services.

## Project Structure

```text
expense-tracker-backend/
|-- alembic/                 # Database migration environment and versions
|-- app/
|   |-- api/                 # API router composition and route modules
|   |-- core/                # Config, database, cache, security, logging, rate limits
|   |-- exceptions/          # Central exception handlers
|   |-- middleware/          # Request logging and security headers
|   |-- models/              # SQLAlchemy models
|   |-- schemas/             # Pydantic request/response schemas
|   |-- services/            # Business logic layer
|   `-- main.py              # FastAPI application factory/module
|-- scripts/                 # Manual/local API test helpers
|-- tests/                   # pytest test suite
|-- .env.example             # Safe environment template
|-- alembic.ini              # Alembic configuration
|-- docker-compose.yml       # Local app + PostgreSQL + Redis stack
|-- Dockerfile               # API runtime image
|-- entrypoint.sh            # Container startup: migrate, seed, run server
|-- requirements.txt         # Python dependencies
`-- README.md
```

## API Base URLs

| Purpose | URL |
| --- | --- |
| API root | `http://127.0.0.1:8000` |
| Swagger UI | `http://127.0.0.1:8000/docs` |
| ReDoc | `http://127.0.0.1:8000/redoc` |
| Health | `http://127.0.0.1:8000/health/` |
| Readiness | `http://127.0.0.1:8000/health/ready` |
| Versioned API | `http://127.0.0.1:8000/api/v1` |

## Environment Variables

Copy the example file and update local values:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Important settings:

| Variable | Description |
| --- | --- |
| `DATABASE_URL` | SQLAlchemy PostgreSQL connection string |
| `POSTGRES_USER` | PostgreSQL username for Docker Compose |
| `POSTGRES_PASSWORD` | PostgreSQL password for Docker Compose |
| `POSTGRES_DB` | PostgreSQL database name |
| `REDIS_URL` | Redis connection URL |
| `SECRET_KEY` | JWT signing secret; must be changed outside local development |
| `ALLOWED_ORIGINS` | Comma-separated CORS origins |
| `ENVIRONMENT` | Runtime environment, for example `development` or `production` |
| `LOG_LEVEL` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, or `CRITICAL` |

Generate a strong local secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

## Local Development

### 1. Create a virtual environment

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source venv/bin/activate
```

### 2. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure PostgreSQL and Redis

The easiest local path is Docker Compose:

```bash
docker compose up -d db redis
```

If you use your own PostgreSQL instance, create the database and update `DATABASE_URL` in `.env`.

### 4. Run migrations

```bash
python -m alembic upgrade head
```

### 5. Seed demo data, optional

```bash
python seed.py
```

### 6. Start the API

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

## Docker Development

Run the full stack:

```bash
docker compose up --build
```

The API container automatically:

1. Runs Alembic migrations.
2. Seeds initial data when needed.
3. Starts Uvicorn on port `8000`.

Stop the stack:

```bash
docker compose down
```

Stop and remove persistent database/cache volumes:

```bash
docker compose down -v
```

## API Endpoints

### Health

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/health/` | No | Liveness check |
| `GET` | `/health/ready` | No | Database and Redis readiness check |

### Authentication

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `POST` | `/api/v1/auth/register` | No | Register a user |
| `POST` | `/api/v1/auth/login` | No | Login with OAuth2 form credentials |
| `POST` | `/api/v1/auth/refresh` | No | Issue a new access token from a refresh token |
| `POST` | `/api/v1/auth/logout` | No | Revoke a refresh token |

### Profile

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `GET` | `/api/v1/profile/` | Bearer token | Get current user profile |
| `PUT` | `/api/v1/profile/` | Bearer token | Update username and/or email |
| `PUT` | `/api/v1/profile/password` | Bearer token | Change password |
| `DELETE` | `/api/v1/profile/` | Bearer token | Delete account |
| `GET` | `/api/v1/profile/stats` | Bearer token | Get user statistics |

### Categories

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `POST` | `/api/v1/categories/` | Bearer token | Create a category |
| `GET` | `/api/v1/categories/` | Bearer token | List current user's categories |
| `PUT` | `/api/v1/categories/{category_id}` | Bearer token | Update a category |
| `DELETE` | `/api/v1/categories/{category_id}` | Bearer token | Delete a category |

### Expenses

| Method | Endpoint | Auth | Description |
| --- | --- | --- | --- |
| `POST` | `/api/v1/expenses/` | Bearer token | Create an expense |
| `GET` | `/api/v1/expenses/` | Bearer token | List expenses with pagination and filters |
| `PUT` | `/api/v1/expenses/{expense_id}` | Bearer token | Update an expense |
| `DELETE` | `/api/v1/expenses/{expense_id}` | Bearer token | Delete an expense |
| `GET` | `/api/v1/expenses/summary/total` | Bearer token | Total expense summary |
| `GET` | `/api/v1/expenses/summary/monthly` | Bearer token | Monthly summary |
| `GET` | `/api/v1/expenses/summary/by-category` | Bearer token | Category summary |

Supported expense list query parameters:

| Parameter | Purpose |
| --- | --- |
| `page` | Page number |
| `size` | Page size |
| `category_id` | Filter by category |
| `q` | Search title or description |
| `min_amount` | Minimum expense amount |
| `max_amount` | Maximum expense amount |
| `start_date` | Start date, date or ISO-8601 datetime |
| `end_date` | End date, date or ISO-8601 datetime |
| `sort_by` | Sort field, for example `created_at`, `amount`, or `title` |
| `order` | `asc` or `desc` |

## Authentication Flow

Register a user:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"student\",\"email\":\"student@example.com\",\"password\":\"student123\"}"
```

Login:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=student@example.com&password=student123"
```

Use the returned access token:

```bash
curl http://127.0.0.1:8000/api/v1/profile/ \
  -H "Authorization: Bearer <access_token>"
```

## Demo Accounts

When seed data is loaded, the following demo accounts may be available:

| Email | Password |
| --- | --- |
| `student@college.com` | `student123` |
| `parent@family.com` | `parent123` |
| `fitness@gym.com` | `fitness123` |
| `traveler@wanderlust.com` | `travel123` |
| `freelancer@dev.com` | `dev123` |

Use demo credentials only for local development.

## Database Migrations

Create a new migration after model changes:

```bash
python -m alembic revision --autogenerate -m "describe change"
```

Apply migrations:

```bash
python -m alembic upgrade head
```

Rollback one migration:

```bash
python -m alembic downgrade -1
```

## Testing

Run the full test suite:

```bash
pytest
```

Run with coverage:

```bash
pytest tests/ --cov=app --cov-report=term-missing
```

The GitHub Actions workflow runs tests against PostgreSQL and Redis services.

## Security Notes

- Never commit `.env`, database dumps, local credentials, or private keys.
- Replace `SECRET_KEY` for every deployed environment.
- Keep `ALLOWED_ORIGINS` restricted to trusted frontend origins.
- Use HTTPS in production so bearer tokens are not sent over plaintext transport.
- The API scopes profile, category, and expense data to the authenticated user.

## Operational Notes

- `/health/` is intended for basic liveness checks.
- `/health/ready` checks database connectivity and reports Redis status.
- Prometheus metrics are exposed by the FastAPI instrumentation middleware.
- Docker Compose creates persistent PostgreSQL and Redis volumes.
- The container entrypoint runs migrations before starting the API.
