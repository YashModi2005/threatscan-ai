"""Shared security state: token revocations, rate-limit counters, email codes and their attempt counts.

Backends (SECURITY_STORE):
  redis     REDIS_URL. Shared by every worker and host. Recommended for production.
  database  The `security_state` table in DATABASE_URL. Shared by every worker using that database and
            survives restarts. The default when REDIS_URL is not set.
  memory    This process only. Development and tests; refused in production.

Every entry has an expiry, so state cleans itself up. Counter updates are atomic in every backend, which
keeps attempt limits exact under concurrent requests.

Failures: production fails closed (HTTP 503: no sign-in without working limits and revocation checks).
Development logs the error and falls back to process memory so local work isn't blocked.
"""
import logging
import time
from typing import Optional

from fastapi import HTTPException
from sqlalchemy import Column, Float, Integer, String, Text, text

from app.core.config import settings
from app.core.database import Base, engine

log = logging.getLogger("threatscan.security_store")


class SecurityState(Base):
    __tablename__ = "security_state"
    key = Column(String(255), primary_key=True)
    value = Column(Text, nullable=True)
    counter = Column(Integer, nullable=False, default=0)
    expires_at = Column(Float, nullable=False, index=True)


def _left(expires_at: float, now: float) -> int:
    return max(1, int(expires_at - now + 0.999))


class MemoryStore:
    """No awaits inside the methods, so each operation is atomic within the event loop."""

    name = "memory"

    def __init__(self):
        self._d: dict[str, list] = {}  # key -> [value, counter, expires_at]

    def _live(self, key: str, now: float):
        entry = self._d.get(key)
        if entry and entry[2] <= now:
            self._d.pop(key, None)
            return None
        return entry

    def _sweep(self, now: float):
        if len(self._d) > 100_000:
            for k in [k for k, e in self._d.items() if e[2] <= now]:
                self._d.pop(k, None)

    async def incr(self, key: str, ttl: int) -> tuple[int, int]:
        now = time.time()
        entry = self._live(key, now)
        if entry is None:
            entry = self._d[key] = [None, 0, now + ttl]
            self._sweep(now)
        entry[1] += 1
        return entry[1], _left(entry[2], now)

    async def count(self, key: str) -> tuple[int, int]:
        now = time.time()
        entry = self._live(key, now)
        return (entry[1], _left(entry[2], now)) if entry else (0, 0)

    async def get(self, key: str) -> Optional[str]:
        entry = self._live(key, time.time())
        return entry[0] if entry else None

    async def set(self, key: str, value: str, ttl: int) -> None:
        now = time.time()
        self._d[key] = [value, 0, now + ttl]
        self._sweep(now)

    async def delete(self, key: str) -> None:
        self._d.pop(key, None)

    async def pop(self, key: str) -> Optional[str]:
        entry = self._live(key, time.time())
        self._d.pop(key, None)
        return entry[0] if entry else None

    async def ping(self) -> None:
        return None


class DatabaseStore:
    """Uses ON CONFLICT ... RETURNING, so it needs SQLite 3.35+ or PostgreSQL."""

    name = "database"
    _SWEEP_EVERY = 500

    def __init__(self):
        self._writes = 0

    async def _write(self, sql: str, **params):
        async with engine.begin() as conn:
            result = await conn.execute(text(sql), params)
            row = result.first() if result.returns_rows else None
        self._writes += 1
        if self._writes % self._SWEEP_EVERY == 0:
            async with engine.begin() as conn:
                await conn.execute(text("DELETE FROM security_state WHERE expires_at <= :now"), {"now": time.time()})
        return row

    async def _read(self, sql: str, **params):
        async with engine.connect() as conn:
            return (await conn.execute(text(sql), params)).first()

    async def incr(self, key: str, ttl: int) -> tuple[int, int]:
        now = time.time()
        # Every SET expression sees the old row, so an expired entry restarts cleanly at 1
        row = await self._write(
            "INSERT INTO security_state (key, value, counter, expires_at) VALUES (:k, NULL, 1, :exp) "
            "ON CONFLICT (key) DO UPDATE SET "
            "counter = CASE WHEN security_state.expires_at <= :now THEN 1 ELSE security_state.counter + 1 END, "
            "value = CASE WHEN security_state.expires_at <= :now THEN NULL ELSE security_state.value END, "
            "expires_at = CASE WHEN security_state.expires_at <= :now THEN :exp ELSE security_state.expires_at END "
            "RETURNING counter, expires_at",
            k=key, now=now, exp=now + ttl,
        )
        return int(row[0]), _left(float(row[1]), now)

    async def count(self, key: str) -> tuple[int, int]:
        now = time.time()
        row = await self._read("SELECT counter, expires_at FROM security_state WHERE key = :k AND expires_at > :now", k=key, now=now)
        return (int(row[0]), _left(float(row[1]), now)) if row else (0, 0)

    async def get(self, key: str) -> Optional[str]:
        row = await self._read("SELECT value FROM security_state WHERE key = :k AND expires_at > :now", k=key, now=time.time())
        return row[0] if row else None

    async def set(self, key: str, value: str, ttl: int) -> None:
        await self._write(
            "INSERT INTO security_state (key, value, counter, expires_at) VALUES (:k, :v, 0, :exp) "
            "ON CONFLICT (key) DO UPDATE SET value = :v, counter = 0, expires_at = :exp",
            k=key, v=value, exp=time.time() + ttl,
        )

    async def delete(self, key: str) -> None:
        await self._write("DELETE FROM security_state WHERE key = :k", k=key)

    async def pop(self, key: str) -> Optional[str]:
        row = await self._write(
            "DELETE FROM security_state WHERE key = :k AND expires_at > :now RETURNING value", k=key, now=time.time()
        )
        return row[0] if row else None

    async def ping(self) -> None:
        await self._read("SELECT 1 FROM security_state LIMIT 1")


class UnsupportedStore(RuntimeError):
    """Raised by ping() for a reachable but unsuitable backend; its message holds no secrets."""


class RedisStore:
    name = "redis"
    _PREFIX = "threatscan:"

    def __init__(self, url: str):
        import redis.asyncio as redis
        self._r = redis.from_url(url, decode_responses=True, socket_timeout=3, socket_connect_timeout=3)

    def _k(self, key: str) -> str:
        return self._PREFIX + key

    async def incr(self, key: str, ttl: int) -> tuple[int, int]:
        k = self._k(key)
        async with self._r.pipeline(transaction=True) as p:
            p.incr(k)
            p.expire(k, ttl, nx=True)  # the window starts at the first hit (EXPIRE NX: Redis 7.0+)
            p.ttl(k)
            n, _, left = await p.execute()
        return int(n), max(1, int(left))

    async def count(self, key: str) -> tuple[int, int]:
        k = self._k(key)
        async with self._r.pipeline(transaction=True) as p:
            p.get(k)
            p.ttl(k)
            value, left = await p.execute()
        return (int(value), max(1, int(left))) if value is not None else (0, 0)

    async def get(self, key: str) -> Optional[str]:
        return await self._r.get(self._k(key))

    async def set(self, key: str, value: str, ttl: int) -> None:
        await self._r.set(self._k(key), value, ex=ttl)

    async def delete(self, key: str) -> None:
        await self._r.delete(self._k(key))

    async def pop(self, key: str) -> Optional[str]:
        return await self._r.getdel(self._k(key))  # Redis 6.2+

    async def ping(self) -> None:
        version = (await self._r.info("server")).get("redis_version", "0")
        if int(str(version).split(".")[0]) < 7:
            raise UnsupportedStore(f"Redis {version} is too old: 7.0+ is required (EXPIRE NX, GETDEL)")


def build_backend():
    choice = settings.security_store
    if choice == "redis":
        if not settings.REDIS_URL:
            raise RuntimeError("SECURITY_STORE=redis requires REDIS_URL.")
        return RedisStore(settings.REDIS_URL)
    if choice == "memory":
        return MemoryStore()
    return DatabaseStore()


class SecurityStore:
    """The configured backend plus the failure policy described at the top of this module."""

    def __init__(self, backend):
        self.primary = backend
        self.fallback: Optional[MemoryStore] = None

    @property
    def backend_name(self) -> str:
        return "memory (fallback)" if self.fallback else self.primary.name

    async def check(self) -> None:
        """Startup connectivity check against the configured backend (no fallback)."""
        await self.primary.ping()

    async def _call(self, op: str, *args):
        backend = self.fallback or self.primary
        try:
            return await getattr(backend, op)(*args)
        except Exception as exc:
            if backend is self.fallback:
                raise
            # Exception type only: messages from Redis clients can include the connection URL
            log.error("Security store '%s' failed during %s: %s", self.primary.name, op, type(exc).__name__)
            if settings.is_production:
                raise HTTPException(status_code=503, detail="Sign-in security service is unavailable. Please try again shortly.")
            if self.fallback is None:
                log.warning("Development only: using in-process memory for security state until restart.")
                self.fallback = MemoryStore()
            return await getattr(self.fallback, op)(*args)

    async def incr(self, key: str, ttl: int) -> tuple[int, int]:
        """Atomically add 1. Returns (count, seconds until the window resets). The window starts at the first hit."""
        return await self._call("incr", key, int(ttl))

    async def count(self, key: str) -> tuple[int, int]:
        return await self._call("count", key)

    async def get(self, key: str) -> Optional[str]:
        return await self._call("get", key)

    async def set(self, key: str, value: str, ttl: int) -> None:
        await self._call("set", key, value, int(ttl))

    async def delete(self, key: str) -> None:
        await self._call("delete", key)

    async def pop(self, key: str) -> Optional[str]:
        """Atomic read-and-delete: only one caller gets the value."""
        return await self._call("pop", key)


store = SecurityStore(build_backend())
