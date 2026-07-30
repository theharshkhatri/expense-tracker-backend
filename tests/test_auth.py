"""Tests for the auth router."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import User

def test_register_user(client: TestClient, db_session: Session):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "newuser",
            "email": "new@example.com",
            "password": "Password123!"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "newuser"
    assert data["email"] == "new@example.com"
    
    # Verify in DB
    user = db_session.query(User).filter_by(email="new@example.com").first()
    assert user is not None


def test_register_duplicate_email(client: TestClient, test_user: User):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "different",
            "email": test_user.email,
            "password": "Password123!"
        }
    )
    assert response.status_code == 409
    assert "Email already registered" in response.json()["detail"]


def test_login_success(client: TestClient, test_user: User):
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": test_user.email,
            "password": "Password123!"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(client: TestClient, test_user: User):
    response = client.post(
        "/api/v1/auth/login",
        data={
            "username": test_user.email,
            "password": "WrongPassword1!"
        }
    )
    assert response.status_code == 401


def test_refresh_token(client: TestClient, test_user: User):
    # First login to get a refresh token
    login_res = client.post(
        "/api/v1/auth/login",
        data={"username": test_user.email, "password": "Password123!"}
    )
    refresh_token = login_res.json()["refresh_token"]

    # Now refresh
    refresh_res = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    assert refresh_res.status_code == 200
    data = refresh_res.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_logout(client: TestClient, test_user: User):
    # Login to get refresh token
    login_res = client.post(
        "/api/v1/auth/login",
        data={"username": test_user.email, "password": "Password123!"}
    )
    refresh_token = login_res.json()["refresh_token"]

    # Logout
    logout_res = client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": refresh_token}
    )
    assert logout_res.status_code == 200

    # Try to refresh with revoked token
    refresh_res = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    assert refresh_res.status_code == 401
