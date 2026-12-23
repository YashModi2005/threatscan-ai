import sys
import uuid

import httpx

# Auto-detect whether backend is running on port 8500 or port 8000
BASE = "http://127.0.0.1:8500/api/v1"
for candidate in ["http://127.0.0.1:8500", "http://127.0.0.1:8000"]:
    try:
        r = httpx.get(f"{candidate}/docs", timeout=1.5)
        if r.status_code == 200 and ("Swagger UI" in r.text or "openapi" in r.text):
            BASE = f"{candidate}/api/v1"
            break
    except Exception:
        continue

print(f"Connecting to ThreatScan API at: {BASE}\n")

print("=== TEST 1: REGISTER ===")
test_email = f"test_{uuid.uuid4().hex[:6]}@threatscan.ai"
r = httpx.post(f"{BASE}/auth/register", json={
    "display_name": "Test Analyst",
    "email": test_email,
    "password": "Password@123"
}, timeout=30.0)
print("Status:", r.status_code)
if r.status_code != 200:
    print("ERROR:", r.text)
    exit(1)
d = r.json()
token = d["access_token"]
print("user_id:", d["user_id"])
print("name:", d["display_name"])
print("token:", token[:30] + "...")

print()
print("=== TEST 2: LOGIN ===")
r2 = httpx.post(f"{BASE}/auth/login", json={"email": test_email, "password": "Password@123"}, timeout=30.0)
print("Status:", r2.status_code)
if r2.status_code != 200:
    print("ERROR:", r2.text)
    exit(1)
print("Login OK!")

print()
print("=== TEST 3: WRONG PASSWORD (expect 401) ===")
r3 = httpx.post(f"{BASE}/auth/login", json={"email": test_email, "password": "wrongpass"}, timeout=30.0)
print("Status:", r3.status_code, "->", r3.json().get("detail"))
assert r3.status_code == 401

print()
print("=== TEST 4: GET /auth/me ===")
r4 = httpx.get(f"{BASE}/auth/me", headers={"Authorization": f"Bearer {token}"}, timeout=30.0)
print("Status:", r4.status_code)
print("Me:", r4.json())
assert r4.status_code == 200

print()
print("=== TEST 5: EMAIL OTP SEND ===")
otp_email = f"otp_{uuid.uuid4().hex[:6]}@threatscan.ai"
r5 = httpx.post(f"{BASE}/auth/send-otp", json={"email": otp_email, "display_name": "OTP User", "password": "Password@123"}, timeout=30.0)
print("Status:", r5.status_code)
otp_data = r5.json()
demo_otp = otp_data.get("demo_otp")
assert r5.status_code == 200
if not demo_otp:
    # Normal: the server never sends the code back. It prints it in its own window (or emails it).
    demo_otp = input("Type the 6-digit code shown in the backend window (or press Enter to skip): ").strip() if sys.stdin.isatty() else ""

print()
print("=== TEST 6: EMAIL OTP VERIFY ===")
r6 = httpx.post(f"{BASE}/auth/verify-otp", json={"email": otp_email, "otp": demo_otp or "000000"}, timeout=30.0)
print("Status:", r6.status_code)
if not demo_otp:
    assert r6.status_code == 400, "a wrong code must be refused"
    print("Skipped the correct code. A wrong code was refused, as it should be.")
elif r6.status_code == 200:
    print("Email OTP login OK:", r6.json()["display_name"])
else:
    print("ERROR:", r6.text)
    exit(1)

print()
print("=" * 40)
print("ALL TESTS PASSED!")
print("=" * 40)
