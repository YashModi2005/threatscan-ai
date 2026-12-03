"""Admin API checks, in-process against a throwaway SQLite database (never backend/threatscan.db).

    python test_admin_api.py
"""
import asyncio
import os
import sys
import tempfile

_tmp = tempfile.mkdtemp(prefix="threatscan-admin-")
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///" + os.path.join(_tmp, "admin.db").replace("\\", "/")
os.environ["ADMIN_EMAILS"] = "listed-admin@admin-check.test"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from httpx import AsyncClient, ASGITransport  # noqa: E402
from app.main import app  # noqa: E402
from app.core.database import AsyncSessionLocal, init_db  # noqa: E402
from app.core.security import create_access_token  # noqa: E402
from app.models.user import User, Scan  # noqa: E402


async def seed():
    async with AsyncSessionLocal() as db:
        db.add_all([
            User(id="usr_analyst", phone_or_email="analyst@admin-check.test", display_name="Analyst", auth_provider="email", user_role="analyst", is_verified=True),
            User(id="usr_dbadmin", phone_or_email="dbadmin@admin-check.test", display_name="DB Admin", auth_provider="email", user_role="admin", is_verified=True),
            User(id="usr_listed", phone_or_email="listed-admin@admin-check.test", display_name="Listed Admin", auth_provider="email", user_role="analyst", is_verified=True),
            Scan(id="scn_analyst1", user_id="usr_analyst", channel="sms", raw_input="hello", risk_score=12.0, risk_tier="Low", detected_category="Legitimate", detected_language="English"),
        ])
        await db.commit()


async def run_tests():
    await init_db()
    await seed()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        r = await ac.get("/api/v1/admin/overview")
        print(f"1. Unauthenticated -> HTTP {r.status_code}")
        assert r.status_code == 401

        analyst = {"Authorization": f"Bearer {create_access_token('usr_analyst')}"}
        r = await ac.get("/api/v1/admin/overview", headers=analyst)
        print(f"2. Non-admin user -> HTTP {r.status_code}")
        assert r.status_code == 403

        for uid in ("usr_dbadmin", "usr_listed"):
            h = {"Authorization": f"Bearer {create_access_token(uid)}"}
            r = await ac.get("/api/v1/admin/overview", headers=h)
            print(f"3. Admin overview as {uid} -> HTTP {r.status_code}")
            assert r.status_code == 200 and r.json()["total_users"] == 3

        admin = {"Authorization": f"Bearer {create_access_token('usr_dbadmin')}"}
        r = await ac.get("/api/v1/admin/users", params={"role": "admin"}, headers=admin)
        roles = {u["id"]: u["user_role"] for u in r.json()["users"]}
        print(f"4. Admin role filter -> {roles}")
        assert set(roles) == {"usr_dbadmin", "usr_listed"} and set(roles.values()) == {"admin"}

        r = await ac.get("/api/v1/admin/users/usr_analyst/scans", headers=admin)
        print(f"5. User-wise scan history -> HTTP {r.status_code}, {r.json()['total']} scans")
        assert r.status_code == 200 and r.json()["total"] == 1

        r = await ac.get("/api/v1/auth/me", headers=admin)
        print(f"6. /auth/me user_role={r.json().get('user_role')}")
        assert r.json().get("user_role") == "admin"

    print("\nALL ADMIN API TESTS PASSED")


if __name__ == "__main__":
    asyncio.run(run_tests())
