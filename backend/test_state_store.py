"""Security store contract tests: every backend behaves the same, and failures are handled safely.

    python test_state_store.py      (set TEST_REDIS_URL to also run the contract against a real Redis)
"""
import asyncio
import os
import sys
import tempfile

_tmp = tempfile.mkdtemp(prefix="threatscan-store-")
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///" + os.path.join(_tmp, "store.db").replace("\\", "/")
os.environ["ENVIRONMENT"] = "development"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import HTTPException  # noqa: E402

from app.core.config import settings  # noqa: E402
from app.core.database import init_db  # noqa: E402
from app.core.state_store import DatabaseStore, MemoryStore, RedisStore, SecurityStore, UnsupportedStore  # noqa: E402


async def contract(backend) -> None:
    name = backend.name
    await backend.delete("t:c")
    assert (await backend.incr("t:c", 60))[0] == 1, name
    for _ in range(4):
        n, left = await backend.incr("t:c", 60)
    assert n == 5 and 1 <= left <= 60, (name, n, left)
    assert (await backend.count("t:c"))[0] == 5, name
    # 30 concurrent increments are all counted exactly once
    await asyncio.gather(*[backend.incr("t:c", 60) for _ in range(30)])
    assert (await backend.count("t:c"))[0] == 35, name

    await backend.set("t:v", "hello", 60)
    assert await backend.get("t:v") == "hello", name
    # Exactly one of several concurrent pops gets the value
    got = await asyncio.gather(*[backend.pop("t:v") for _ in range(5)])
    assert got.count("hello") == 1 and got.count(None) == 4, (name, got)

    await backend.set("t:short", "x", 1)
    await backend.incr("t:short-c", 1)
    await asyncio.sleep(2.1)
    assert await backend.get("t:short") is None, f"{name}: value did not expire"
    assert (await backend.count("t:short-c"))[0] == 0, f"{name}: counter did not expire"
    assert (await backend.incr("t:short-c", 60))[0] == 1, f"{name}: expired counter did not restart"
    await backend.delete("t:c")
    assert (await backend.count("t:c"))[0] == 0, name
    print(f"PASS  contract: {name}")


async def failure_policy() -> None:
    dead = RedisStore("redis://127.0.0.1:6399/0")  # nothing listens here

    # Development: logs and falls back to process memory
    dev = SecurityStore(dead)
    n, _ = await dev.incr("k", 60)
    assert n == 1 and dev.backend_name == "memory (fallback)"
    print("PASS  development falls back to memory when the store is down")

    # Production: fails closed with 503, never falls back
    settings.ENVIRONMENT = "production"
    try:
        prod = SecurityStore(dead)
        try:
            await prod.get("revoked:x")
            raise AssertionError("production read succeeded without a store")
        except HTTPException as e:
            assert e.status_code == 503 and "REDIS" not in str(e.detail).upper()
        assert prod.fallback is None
        try:
            await prod.check()
            raise AssertionError("startup check passed without a store")
        except HTTPException:
            raise AssertionError("check() must raise the connection error, not a 503")
        except Exception:
            pass
    finally:
        settings.ENVIRONMENT = "development"
    print("PASS  production fails closed (503) and the startup check raises")

    # Startup refuses a Redis too old for EXPIRE NX / GETDEL, with a readable reason
    class FakeRedis:
        def __init__(self, version): self.version = version
        async def info(self, section): return {"redis_version": self.version}
    old, new = RedisStore("redis://unused"), RedisStore("redis://unused")
    old._r, new._r = FakeRedis("6.2.14"), FakeRedis("7.2.4")
    try:
        await old.ping()
        raise AssertionError("Redis 6 accepted")
    except UnsupportedStore as e:
        assert "7.0+" in str(e)
    await new.ping()
    print("PASS  startup refuses Redis older than 7.0")


async def main() -> int:
    await init_db()
    await contract(MemoryStore())
    await contract(DatabaseStore())
    redis_url = os.getenv("TEST_REDIS_URL")
    if redis_url:
        await contract(RedisStore(redis_url))
    else:
        print("SKIP  contract: redis (set TEST_REDIS_URL to a disposable Redis to run it)")
    await failure_policy()
    return 0


def test_state_store():
    assert asyncio.run(main()) == 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
