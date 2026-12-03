import httpx
import uuid
import sys
import os
import sqlite3

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

# Auto-detect whether backend is running on port 8500 or port 8000
BASE = "http://127.0.0.1:8500/api/v1"
ADMIN_URL = "http://127.0.0.1:8500/api/v1/admin"  # the root-level /admin duplicate was removed
for candidate in ["http://127.0.0.1:8500", "http://127.0.0.1:8000"]:
    try:
        r = httpx.get(f"{candidate}/docs", timeout=1.5)
        if r.status_code == 200 and ("Swagger UI" in r.text or "openapi" in r.text):
            BASE = f"{candidate}/api/v1"
            ADMIN_URL = f"{candidate}/api/v1/admin"
            break
    except Exception:
        continue

print(f"Connecting to ThreatScan API at: {BASE}")
print(f"Admin endpoints at: {ADMIN_URL}\n")

# TEST 1: No credentials -> 401
print("=== TEST 1: NO CREDENTIALS (expect 401) ===")
r1 = httpx.get(f"{ADMIN_URL}/users")
print("Status:", r1.status_code)
assert r1.status_code == 401, f"Expected 401, got {r1.status_code}"
print("Pass: 401 Unauthorized without credentials\n")

# TEST 2: User whose email contains 'admin' but role 'analyst' -> 403 (authenticated, not an admin)
print("=== TEST 2: EMAIL CONTAINS 'admin' BUT ROLE 'analyst' (expect 403) ===")
fake_admin_email = f"admin_impostor_{uuid.uuid4().hex[:6]}@example.com"
r_reg = httpx.post(f"{BASE}/auth/register", json={
    "display_name": "Admin Impostor",
    "email": fake_admin_email,
    "password": "Password@123"
})
if r_reg.status_code != 200:
    print("Registration failed:", r_reg.text)
    sys.exit(1)

analyst_token = r_reg.json()["access_token"]
r2 = httpx.get(f"{ADMIN_URL}/users", headers={"Authorization": f"Bearer {analyst_token}"})
print("Status:", r2.status_code)
assert r2.status_code == 403, f"Expected 403, got {r2.status_code}"
print("Pass: User with 'admin' in email but user_role='analyst' denied with 403\n")

# TEST 3: User with user_role == 'admin' -> 200
print("=== TEST 3: USER WITH user_role == 'admin' (expect 200) ===")
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BACKEND_DIR, "threatscan.db")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
cur.execute("SELECT user_id FROM users WHERE user_role = 'admin' LIMIT 1")
admin_row = cur.fetchone()
if not admin_row:
    admin_uid = f"usr_admin_{uuid.uuid4().hex[:8]}"
    cur.execute(
        "INSERT INTO users (user_id, email, full_name, login_method, password_hash, user_role, is_email_verified, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))",
        (admin_uid, f"sysadmin_{uuid.uuid4().hex[:4]}@threatscan.ai", "Master Admin", "email", "", "admin", 1)
    )
    conn.commit()
else:
    admin_uid = admin_row[0]
conn.close()

from app.core.security import create_access_token
admin_jwt = create_access_token(admin_uid)

r3 = httpx.get(f"{ADMIN_URL}/users", headers={"Authorization": f"Bearer {admin_jwt}"})
print("Status:", r3.status_code)
assert r3.status_code == 200, f"Expected 200, got {r3.status_code}"
print(f"Pass: Admin user successfully accessed admin endpoint (returned {len(r3.json())} users)\n")

# TEST 4: Basic auth with wrong password -> 401
print("=== TEST 4: BASIC AUTH WRONG PASSWORD (expect 401) ===")
r4 = httpx.get(f"{ADMIN_URL}/users", auth=("admin", "WrongAdminPassword123!"))
print("Status:", r4.status_code)
assert r4.status_code == 401, f"Expected 401, got {r4.status_code}"
print("Pass: Basic auth with wrong password denied with 401\n")

print("=" * 45)
print("ALL ADMIN SECURITY TESTS PASSED!")
print("=" * 45)
