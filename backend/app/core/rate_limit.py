"""Rate limits for the auth and scan endpoints, kept in the shared security store.

Each rule "<count>/<seconds>" is a fixed window that starts at the first request: the count-plus-one-th
request inside the window gets 429 with Retry-After. Counting happens atomically *before* the guarded work,
so concurrent requests cannot slip past a limit.
"""
from fastapi import HTTPException, Request

from app.core.state_store import store

DEFAULT_MESSAGE = "Too many attempts. Please wait and try again."


def parse_rule(rule: str) -> tuple[int, int]:
    """'5/900' -> (5, 900). A malformed rule falls back to a strict default instead of disabling the limit."""
    try:
        count, seconds = rule.split("/")
        return max(1, int(count)), max(1, int(seconds))
    except (ValueError, AttributeError):
        return 5, 300


def too_many(seconds: int, message: str = DEFAULT_MESSAGE) -> HTTPException:
    return HTTPException(status_code=429, detail=message, headers={"Retry-After": str(seconds)})


async def hit(key: str, rule: str, message: str = DEFAULT_MESSAGE) -> None:
    """Count one request against `key`, raising 429 once the limit is exceeded."""
    limit, window = parse_rule(rule)
    count, left = await store.incr(f"rl:{key}", window)
    if count > limit:
        raise too_many(left, message)


async def reset(key: str) -> None:
    await store.delete(f"rl:{key}")


def client_ip(request: Request) -> str:
    # Uvicorn replaces the peer address with the X-Forwarded-For client only when the peer is listed in
    # --forwarded-allow-ips (see SECURITY.md), so a client cannot pick its own rate-limit key.
    return request.client.host if request.client else "unknown"
