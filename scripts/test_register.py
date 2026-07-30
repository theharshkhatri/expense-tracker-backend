import sys
from pathlib import Path
# ensure project root is on sys.path when running this script from scripts/
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.main import app

print('running test_register.py')
client = TestClient(app)

resp = client.post('/auth/register', json={
    'username': 'harsh123',
    'email': 'harsh@gmail.com',
    'password': 'SecurePass123'  # 8+ chars, uppercase, digit
})

print('status_code=', resp.status_code)
print('response_body=', resp.text)
print('response_json=', None)
try:
    print(resp.json())
except Exception as e:
    print('json parse error:', e)

