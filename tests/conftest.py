"""Pytest fixtures and configuration."""

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

# Set environment variables for testing before importing app modules
os.environ["ENVIRONMENT"] = "testing"
os.environ["SECRET_KEY"] = "test_secret_key_that_is_at_least_32_chars_long!"

from app.core.database import Base, get_db
from app.core.config import get_settings
from app.main import app
from app.models import Category, Expense, User
from app.core.security import hash_password

settings = get_settings()

# For tests, we use the same database but we wrap every test in a transaction
# that gets rolled back. This ensures tests are isolated and don't pollute the DB.

engine = create_engine(settings.database_url)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    """Create all tables in the database before running tests."""
    # Note: In a real CI environment with a dedicated test DB, 
    # we would run Alembic migrations here instead.
    # For simplicity in local testing, we create tables directly.
    Base.metadata.create_all(bind=engine)
    yield
    # We do not drop tables here so the DB can still be inspected if needed.


@pytest.fixture
def db_session() -> Generator[Session, None, None]:
    """Provide a transactional database session for a test."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Provide a FastAPI TestClient with overridden get_db dependency."""
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session: Session) -> User:
    """Create a test user in the database."""
    user = User(
        username="testuser",
        email="test@example.com",
        hashed_password=hash_password("Password123!")
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def auth_headers(client: TestClient, test_user: User) -> dict[str, str]:
    """Return authorization headers for the test user."""
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": "test@example.com",
            "password": "Password123!"
        }
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def test_category(db_session: Session, test_user: User) -> Category:
    """Create a test category in the database."""
    category = Category(
        name="Test Category",
        description="A category for testing",
        user_id=test_user.id
    )
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)
    return category


@pytest.fixture
def test_expense(db_session: Session, test_user: User, test_category: Category) -> Expense:
    """Create a test expense in the database."""
    expense = Expense(
        title="Test Expense",
        amount=99.99,
        description="An expense for testing",
        category_id=test_category.id,
        user_id=test_user.id
    )
    db_session.add(expense)
    db_session.commit()
    db_session.refresh(expense)
    return expense
