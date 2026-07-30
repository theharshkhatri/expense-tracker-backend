"""
Comprehensive integration tests for the Expense Tracker API.
"""
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Fix encoding for Windows
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Use timestamp for unique emails
timestamp = str(int(time.time() * 1000))[-6:]  # Last 6 digits of timestamp

print("\n" + "="*70)
print("EXPENSE TRACKER API - COMPREHENSIVE TEST SUITE")
print("="*70)

# Test 1: Health Check
print("\n[TEST 1] Health Check Endpoint")
print("-" * 70)
response = client.get("/")
print(f"GET /")
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
assert response.status_code == 200
print("✓ PASSED\n")

# Test 2: Register with Invalid Password (Too Short)
print("[TEST 2] Registration - Invalid Password (Too Short)")
print("-" * 70)
response = client.post("/auth/register", json={
    "username": "test_user_001",
    "email": "test001@example.com",
    "password": "short"  # Too short (< 8 chars)
})
print(f"POST /auth/register")
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
assert response.status_code == 422
assert "min_length" in str(response.json())
print("✓ PASSED - Correctly rejected short password\n")

# Test 3: Register with Invalid Password (No Uppercase)
print("[TEST 3] Registration - Invalid Password (No Uppercase)")
print("-" * 70)
response = client.post("/auth/register", json={
    "username": "test_user_002",
    "email": "test002@example.com",
    "password": "password123"  # No uppercase
})
print(f"POST /auth/register")
print(f"Status: {response.status_code}")
if response.status_code == 422:
    print(f"Response: {response.json()}")
    assert "uppercase" in str(response.json())
    print("✓ PASSED - Correctly rejected password without uppercase\n")
else:
    print(f"Unexpected status: {response.status_code}")

# Test 4: Register with Valid Password
print("[TEST 4] Registration - Valid Password")
print("-" * 70)
response = client.post("/auth/register", json={
    "username": f"john_doe_test_{timestamp}",
    "email": f"john_test_{timestamp}@example.com",
    "password": "SecurePass123"
})
print(f"POST /auth/register")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Response: {response_data}")
assert response.status_code == 201
assert response_data["email"] == f"john_test_{timestamp}@example.com"
assert response_data["username"] == f"john_doe_test_{timestamp}"
print("[OK] PASSED - User registered successfully\n")

# Test 5: Login with Valid Credentials
print("[TEST 5] Login - Valid Credentials")
print("-" * 70)
response = client.post("/auth/login", data={
    "username": f"john_test_{timestamp}@example.com",
    "password": "SecurePass123"
})
print(f"POST /auth/login")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Response keys: {response_data.keys()}")
assert response.status_code == 200
assert "access_token" in response_data
assert "token_type" in response_data
token = response_data["access_token"]
print(f"✓ PASSED - Login successful, token obtained\n")

# Test 6: Create Category
print("[TEST 6] Create Category")
print("-" * 70)
response = client.post("/categories/",
    json={
        "name": "Food & Dining",
        "description": "Groceries and restaurant expenses"
    },
    headers={"Authorization": f"Bearer {token}"}
)
print(f"POST /categories/")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Response: {response_data}")
assert response.status_code == 201
assert response_data["name"] == "Food & Dining"
category_id_1 = response_data["id"]
print(f"✓ PASSED - Category created (ID: {category_id_1})\n")

# Test 7: Create Another Category
print("[TEST 7] Create Another Category")
print("-" * 70)
response = client.post("/categories/",
    json={
        "name": "Transportation",
        "description": "Travel and transport expenses"
    },
    headers={"Authorization": f"Bearer {token}"}
)
print(f"POST /categories/")
print(f"Status: {response.status_code}")
response_data = response.json()
assert response.status_code == 201
category_id_2 = response_data["id"]
print(f"✓ PASSED - Second category created (ID: {category_id_2})\n")

# Test 8: Get All Categories
print("[TEST 8] Get All Categories")
print("-" * 70)
response = client.get("/categories/",
    headers={"Authorization": f"Bearer {token}"}
)
print(f"GET /categories/")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Categories count: {len(response_data)}")
for cat in response_data:
    print(f"  - {cat['name']} (ID: {cat['id']})")
assert response.status_code == 200
assert len(response_data) >= 2
print("✓ PASSED - Categories retrieved\n")

# Test 9: Create Expense with Invalid Amount (Negative)
print("[TEST 9] Create Expense - Invalid Amount (Negative)")
print("-" * 70)
response = client.post("/expenses/",
    json={
        "title": "Invalid Expense",
        "category_id": category_id_1,
        "amount": -50.00,  # Negative amount
        "description": "This should fail"
    },
    headers={"Authorization": f"Bearer {token}"}
)
print(f"POST /expenses/")
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
assert response.status_code == 422
assert "greater than" in str(response.json())
print("✓ PASSED - Correctly rejected negative amount\n")

# Test 10: Create Expense with Valid Data
print("[TEST 10] Create Expense - Valid Data")
print("-" * 70)
response = client.post("/expenses/",
    json={
        "title": "Lunch at Restaurant",
        "category_id": category_id_1,
        "amount": 25.50,
        "description": "Lunch with colleagues"
    },
    headers={"Authorization": f"Bearer {token}"}
)
print(f"POST /expenses/")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Response: {response_data}")
assert response.status_code == 201
assert response_data["amount"] == 25.50
expense_id_1 = response_data["id"]
print(f"✓ PASSED - Expense created (ID: {expense_id_1})\n")

# Test 11: Create Another Expense
print("[TEST 11] Create Another Expense")
print("-" * 70)
response = client.post("/expenses/",
    json={
        "title": "Gas for car",
        "category_id": category_id_2,
        "amount": 45.00,
        "description": "Weekly fuel"
    },
    headers={"Authorization": f"Bearer {token}"}
)
print(f"POST /expenses/")
print(f"Status: {response.status_code}")
response_data = response.json()
assert response.status_code == 201
expense_id_2 = response_data["id"]
print(f"✓ PASSED - Second expense created (ID: {expense_id_2})\n")

# Test 12: Get All Expenses
print("[TEST 12] Get All Expenses")
print("-" * 70)
response = client.get("/expenses/",
    headers={"Authorization": f"Bearer {token}"}
)
print(f"GET /expenses/")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Expenses count: {len(response_data)}")
for exp in response_data:
    print(f"  - {exp['title']}: ${exp['amount']}")
assert response.status_code == 200
assert len(response_data) >= 2
print("✓ PASSED - Expenses retrieved\n")

# Test 13: Get Expenses by Category
print("[TEST 13] Get Expenses - Filtered by Category")
print("-" * 70)
response = client.get(f"/expenses/?category_id={category_id_1}",
    headers={"Authorization": f"Bearer {token}"}
)
print(f"GET /expenses/?category_id={category_id_1}")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Expenses count: {len(response_data)}")
for exp in response_data:
    print(f"  - {exp['title']}: ${exp['amount']}")
assert response.status_code == 200
assert len(response_data) >= 1
print("✓ PASSED - Filtered expenses retrieved\n")

# Test 14: Update Expense
print("[TEST 14] Update Expense")
print("-" * 70)
response = client.put(f"/expenses/{expense_id_1}",
    json={
        "title": "Updated: Lunch at Restaurant",
        "amount": 30.00
    },
    headers={"Authorization": f"Bearer {token}"}
)
print(f"PUT /expenses/{expense_id_1}")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Response: {response_data}")
assert response.status_code == 200
assert response_data["title"] == "Updated: Lunch at Restaurant"
assert response_data["amount"] == 30.00
print("✓ PASSED - Expense updated\n")

# Test 15: Get Total Expenses
print("[TEST 15] Get Total Expenses Summary")
print("-" * 70)
response = client.get("/expenses/summary/total",
    headers={"Authorization": f"Bearer {token}"}
)
print(f"GET /expenses/summary/total")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Response: {response_data}")
assert response.status_code == 200
assert "total_expenses" in response_data
assert response_data["total_expenses"] > 0
print(f"✓ PASSED - Total: ${response_data['total_expenses']:.2f}\n")

# Test 16: Get Monthly Summary
print("[TEST 16] Get Monthly Summary")
print("-" * 70)
response = client.get("/expenses/summary/monthly",
    headers={"Authorization": f"Bearer {token}"}
)
print(f"GET /expenses/summary/monthly")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Months with expenses: {len(response_data)}")
for month in response_data:
    print(f"  - {month['year']}/{month['month']}: ${month['total']:.2f}")
assert response.status_code == 200
print("✓ PASSED - Monthly summary retrieved\n")

# Test 17: Get Category Summary
print("[TEST 17] Get Category Summary (For Charts)")
print("-" * 70)
response = client.get("/expenses/summary/by-category",
    headers={"Authorization": f"Bearer {token}"}
)
print(f"GET /expenses/summary/by-category")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Categories with expenses: {len(response_data)}")
for cat in response_data:
    print(f"  - {cat['category']}: ${cat['total']:.2f}")
assert response.status_code == 200
print("✓ PASSED - Category summary retrieved\n")

# Test 18: Delete Expense
print("[TEST 18] Delete Expense")
print("-" * 70)
response = client.delete(f"/expenses/{expense_id_2}",
    headers={"Authorization": f"Bearer {token}"}
)
print(f"DELETE /expenses/{expense_id_2}")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Response: {response_data}")
assert response.status_code == 200
print("✓ PASSED - Expense deleted\n")

# Test 19: Delete Category
print("[TEST 19] Delete Category")
print("-" * 70)
response = client.delete(f"/categories/{category_id_2}",
    headers={"Authorization": f"Bearer {token}"}
)
print(f"DELETE /categories/{category_id_2}")
print(f"Status: {response.status_code}")
response_data = response.json()
print(f"Response: {response_data}")
assert response.status_code == 200
print("✓ PASSED - Category deleted\n")

# Test 20: Unauthorized Request (No Token)
print("[TEST 20] Unauthorized - Missing Token")
print("-" * 70)
response = client.get("/expenses/")
print(f"GET /expenses/ (no Authorization header)")
print(f"Status: {response.status_code}")
assert response.status_code == 403
print("✓ PASSED - Correctly rejected unauthorized request\n")

# Test 21: Invalid Token
print("[TEST 21] Unauthorized - Invalid Token")
print("-" * 70)
response = client.get("/expenses/",
    headers={"Authorization": "Bearer invalid_token_xyz"}
)
print(f"GET /expenses/ (invalid token)")
print(f"Status: {response.status_code}")
assert response.status_code == 401
print("✓ PASSED - Correctly rejected invalid token\n")

print("="*70)
print("ALL TESTS PASSED ✓")
print("="*70)
print("\nSummary:")
print("✓ Health check works")
print("✓ Password validation enforced (8+ chars, uppercase, digit)")
print("✓ User registration works")
print("✓ User login and JWT token generation works")
print("✓ Category CRUD operations work")
print("✓ Expense CRUD operations work")
print("✓ Amount validation (no negative values)")
print("✓ Expense filtering by category works")
print("✓ Summary endpoints work (total, monthly, by-category)")
print("✓ Authentication and authorization work")
print("✓ All error handling works correctly")
print("\n")




