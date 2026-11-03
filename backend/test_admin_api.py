import asyncio
import sys
import os

# Ensure backend root is on sys.path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

from app.main import app
from app.core.security import create_access_token
from httpx import AsyncClient, ASGITransport

async def run_tests():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # Test 1: Unauthenticated request to /api/v1/admin/overview -> 401
        r = await ac.get("/api/v1/admin/overview")
        print(f"1. Unauthenticated -> HTTP {r.status_code}")
        assert r.status_code == 401, f"Expected 401, got {r.status_code}"

        # Test 2: Regular analyst user token -> 403 Forbidden
        analyst_token = create_access_token("usr_regular_analyst")
        r = await ac.get("/api/v1/admin/overview", headers={"Authorization": f"Bearer {analyst_token}"})
        print(f"2. Non-admin user -> HTTP {r.status_code} ({r.json().get('detail')})")
        assert r.status_code == 403, f"Expected 403, got {r.status_code}"

        # Test 3: Admin user token -> 200 OK
        # usr_d049eca5ca is analyst@threatscan.ai with user_role='admin'
        admin_token = create_access_token("usr_d049eca5ca")
        r = await ac.get("/api/v1/admin/overview", headers={"Authorization": f"Bearer {admin_token}"})
        print(f"3. Admin overview -> HTTP {r.status_code}")
        assert r.status_code == 200, f"Expected 200, got {r.status_code}"
        overview = r.json()
        print(f"   Overview metrics: Total Users={overview['total_users']}, Total Scans={overview['total_scans']}, Email Scans={overview['email_scans']}, Message Scans={overview['message_scans']}, QR Scans={overview['qr_scans']}, High Risk Scans={overview['high_risk_scans']}")

        # Test 4: Admin Users list
        r = await ac.get("/api/v1/admin/users", headers={"Authorization": f"Bearer {admin_token}"})
        print(f"4. Admin users directory -> HTTP {r.status_code}")
        assert r.status_code == 200, f"Expected 200, got {r.status_code}"
        users_data = r.json()
        print(f"   Total registered users: {users_data['total']}")
        for u in users_data["users"]:
            print(f"   - User: {u['display_name']} ({u['email']}), Role: {u['user_role']}, Scans: {u['total_scans']}, Last: {u.get('last_scan_date')}")

        # Test 5: Admin User Scans for usr_d049eca5ca
        r = await ac.get("/api/v1/admin/users/usr_d049eca5ca/scans", headers={"Authorization": f"Bearer {admin_token}"})
        print(f"5. User-wise scan history -> HTTP {r.status_code}")
        assert r.status_code == 200, f"Expected 200, got {r.status_code}"
        user_scans = r.json()
        print(f"   User {user_scans['user']['email']} has {user_scans['total']} scans:")
        for s in user_scans["scans"]:
            ind_str = ", ".join([i.encode("ascii", "ignore").decode("ascii") for i in s.get("indicators", [])])
            summ_str = s.get("short_summary", "")[:60].encode("ascii", "ignore").decode("ascii")
            prev_str = s.get("raw_input_preview", "")[:50].encode("ascii", "ignore").decode("ascii")
            print(f"   - [{s['channel']}] Risk: {s['risk_tier']} ({s['risk_score']}/100) | Category: {s['detected_category']}")
            print(f"     Preview: {prev_str}...")
            print(f"     Indicators: {ind_str}")
            print(f"     Summary: {summ_str}...")

        # Test 6: Verify /auth/me returns user_role
        r = await ac.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {admin_token}"})
        print(f"6. Auth Me endpoint -> HTTP {r.status_code}, user_role={r.json().get('user_role')}")
        assert r.status_code == 200
        assert r.json().get("user_role") == "admin"

        print("\n==============================================")
        print(">>> ALL ADMIN BACKEND AND SECURITY TESTS PASSED! <<<")
        print("==============================================")

if __name__ == "__main__":
    asyncio.run(run_tests())
