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

# Use timestamp for unique data
timestamp = str(int(time.time() * 1000))[-6:]

print("\n[EXPENSE TRACKER API - COMPREHENSIVE TESTS]")
print("=" * 70)

# 1. Health check
r = client.get("/")
assert r.status_code == 200, "Health check failed"
print("[OK] Health check passed")

# 2-3. Validation tests
r = client.post("/auth/register", json={"username": "u1", "email": "e1@t.com", "password": "short"})
assert r.status_code == 422, "Should reject short password"
print("[OK] Password validation (length) works")

r = client.post("/auth/register", json={"username": "u2", "email": "e2@t.com", "password": "password123"})
assert r.status_code == 422, "Should reject password without uppercase"
print("[OK] Password validation (uppercase) works")

# 4. Register user
email = f"test_{timestamp}@example.com"
username = f"user_{timestamp}"
r = client.post("/auth/register", json={"username": username, "email": email, "password": "SecurePass123"})
assert r.status_code == 201, f"Registration failed: {r.json()}"
print(f"[OK] User registered: {email}")

# 5. Login
r = client.post("/auth/login", data={"username": email, "password": "SecurePass123"})
assert r.status_code == 200, "Login failed"
token = r.json()["access_token"]
print("[OK] Login successful, token obtained")

# 6-7. Create categories
r = client.post("/categories/", json={"name": f"Food_{timestamp}", "description": "Food items"},
                headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 201, f"Category creation failed: {r.json()}"
cat_id_1 = r.json()["id"]
print(f"[OK] Category 1 created (ID: {cat_id_1})")

r = client.post("/categories/", json={"name": f"Transport_{timestamp}", "description": "Transport"},
                headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 201, "Category 2 creation failed"
cat_id_2 = r.json()["id"]
print(f"[OK] Category 2 created (ID: {cat_id_2})")

# 8. Get categories
r = client.get("/categories/", headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 200 and len(r.json()) >= 2, "Get categories failed"
print(f"[OK] Retrieved {len(r.json())} categories")

# 9. Create expenses with validation
r = client.post("/expenses/", json={"title": "Invalid", "category_id": cat_id_1, "amount": -50},
                headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 422, "Should reject negative amount"
print("[OK] Amount validation (negative) works")

r = client.post("/expenses/", json={"title": "Lunch", "category_id": cat_id_1, "amount": 25.50},
                headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 201, f"Expense creation failed: {r.json()}"
exp_id_1 = r.json()["id"]
print(f"[OK] Expense 1 created (ID: {exp_id_1})")

r = client.post("/expenses/", json={"title": "Gas", "category_id": cat_id_2, "amount": 45.00},
                headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 201, "Expense 2 creation failed"
exp_id_2 = r.json()["id"]
print(f"[OK] Expense 2 created (ID: {exp_id_2})")

# 10. Get expenses
r = client.get("/expenses/", headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 200 and len(r.json()) >= 2, "Get expenses failed"
print(f"[OK] Retrieved {len(r.json())} expenses")

# 11. Filter expenses by category
r = client.get(f"/expenses/?category_id={cat_id_1}", headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 200 and len(r.json()) >= 1, "Filter expenses failed"
print(f"[OK] Filtered expenses by category: {len(r.json())} found")

# 12. Update expense
r = client.put(f"/expenses/{exp_id_1}", json={"amount": 30.00},
              headers={"Authorization": f"Bearer {token}"})
if r.status_code != 200:
    print(f"Update response: {r.status_code} - {r.json()}")
assert r.status_code == 200 and r.json()["amount"] == 30.00, f"Update failed: {r.json()}"
print("[OK] Expense updated successfully")

# 13. Summary endpoints
r = client.get("/expenses/summary/total", headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 200 and r.json()["total_expenses"] > 0, "Total summary failed"
print(f"[OK] Total expenses: ${r.json()['total_expenses']:.2f}")

r = client.get("/expenses/summary/monthly", headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 200 and len(r.json()) > 0, "Monthly summary failed"
print(f"[OK] Monthly summary: {len(r.json())} periods")

r = client.get("/expenses/summary/by-category", headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 200 and len(r.json()) > 0, "Category summary failed"
print(f"[OK] Category summary: {len(r.json())} categories")

# 14. Delete operations
r = client.delete(f"/expenses/{exp_id_2}", headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 200, "Delete expense failed"
print("[OK] Expense deleted")

r = client.delete(f"/categories/{cat_id_2}", headers={"Authorization": f"Bearer {token}"})
assert r.status_code == 200, "Delete category failed"
print("[OK] Category deleted")

# 15. Authentication tests
r = client.get("/expenses/")
assert r.status_code in [401, 403], f"Should require auth, got {r.status_code}"
print("[OK] Unauthorized request correctly rejected")

r = client.get("/expenses/", headers={"Authorization": "Bearer invalid"})
assert r.status_code == 401, "Should reject invalid token"
print("[OK] Invalid token correctly rejected")

print("=" * 70)
print("[SUCCESS] ALL TESTS PASSED!")
print("=" * 70)
print("\nAPI Endpoints verified:")
print("  [OK] Auth: Register, Login")
print("  [OK] Categories: Create, Read, Delete")
print("  [OK] Expenses: Create, Read, Update, Delete")
print("  [OK] Summaries: Total, Monthly, By-Category")
print("  [OK] Validation & Error Handling")
print("  [OK] Authentication & Authorization")
print("\n")


