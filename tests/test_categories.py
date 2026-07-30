"""Tests for the categories router."""

from fastapi.testclient import TestClient

from app.models import Category


def test_create_category(client: TestClient, auth_headers: dict):
    response = client.post(
        "/api/v1/categories/",
        headers=auth_headers,
        json={
            "name": "Entertainment",
            "description": "Movies, games, etc."
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Entertainment"


def test_get_categories(client: TestClient, auth_headers: dict, test_category: Category):
    response = client.get("/api/v1/categories/", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert data[0]["name"] == test_category.name


def test_update_category(client: TestClient, auth_headers: dict, test_category: Category):
    response = client.put(
        f"/api/v1/categories/{test_category.id}",
        headers=auth_headers,
        json={
            "name": "Updated Name"
        }
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"


def test_delete_category(client: TestClient, auth_headers: dict, test_category: Category):
    response = client.delete(
        f"/api/v1/categories/{test_category.id}",
        headers=auth_headers
    )
    assert response.status_code == 200

    # Verify deletion
    get_res = client.get("/api/v1/categories/", headers=auth_headers)
    assert len(get_res.json()) == 0
