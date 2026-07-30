"""Tests for the expenses router."""

from fastapi.testclient import TestClient

from app.models import Expense


def test_create_expense(client: TestClient, auth_headers: dict, test_category):
    response = client.post(
        "/api/v1/expenses/",
        headers=auth_headers,
        json={
            "title": "Groceries",
            "amount": 150.50,
            "description": "Weekly groceries",
            "category_id": test_category.id
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Groceries"
    assert data["amount"] == 150.50


def test_get_expenses(client: TestClient, auth_headers: dict, test_expense: Expense):
    response = client.get("/api/v1/expenses/", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert len(data["items"]) >= 1
    assert data["items"][0]["title"] == test_expense.title


def test_update_expense(client: TestClient, auth_headers: dict, test_expense: Expense):
    response = client.put(
        f"/api/v1/expenses/{test_expense.id}",
        headers=auth_headers,
        json={
            "title": "Updated Title",
            "amount": 200.0
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["amount"] == 200.0


def test_delete_expense(client: TestClient, auth_headers: dict, test_expense: Expense):
    response = client.delete(
        f"/api/v1/expenses/{test_expense.id}",
        headers=auth_headers
    )
    assert response.status_code == 200

    # Verify deletion
    get_res = client.get("/api/v1/expenses/", headers=auth_headers)
    assert len(get_res.json()["items"]) == 0


def test_expense_summaries(client: TestClient, auth_headers: dict, test_expense: Expense):
    # Total
    total_res = client.get("/api/v1/expenses/summary/total", headers=auth_headers)
    assert total_res.status_code == 200
    assert total_res.json()["total_expenses"] == test_expense.amount

    # Monthly
    monthly_res = client.get("/api/v1/expenses/summary/monthly", headers=auth_headers)
    assert monthly_res.status_code == 200
    assert len(monthly_res.json()) >= 1

    # Category
    cat_res = client.get("/api/v1/expenses/summary/by-category", headers=auth_headers)
    assert cat_res.status_code == 200
    assert len(cat_res.json()) >= 1
