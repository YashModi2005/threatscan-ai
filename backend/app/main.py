import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

from app.core.config import settings
from app.core.database import init_db
from app.core.security import CSRF_HEADER
from app.core.state_store import store as security_store, UnsupportedStore
from app.api import auth, scans, trends, export, metrics, admin, assistant

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    try:
        await security_store.check()
    except Exception as exc:
        # Only our own message is printed: client errors can include the connection URL and password
        reason = str(exc) if isinstance(exc, UnsupportedStore) else type(exc).__name__
        if settings.is_production:
            # No revocation or rate-limit checks without the store: refuse to serve rather than fail open
            raise RuntimeError(f"Security store '{settings.security_store}' is unusable ({reason}).") from None
        print(f"[SECURITY STORE] '{settings.security_store}' unusable ({reason}); development falls back to memory.")
    print(f"[SECURITY STORE] Using '{settings.security_store}' for sessions, rate limits and email codes.")
    yield

app = FastAPI(
    title="ThreatScan AI — Forensic Threat Intelligence API",
    description="""
    ### 🛡️ ThreatScan AI API Documentation
    Checks emails, SMS, WhatsApp messages, links and QR codes for scams and phishing.

    All endpoints live under `/api/v1`. Admin endpoints (`/api/v1/admin/...`) need an administrator
    session (sign in to the web app) or HTTP Basic with `ADMIN_USERNAME` / `ADMIN_PASSWORD`.
    """,
    version="1.0.0",
    # Interactive docs expose the whole API surface; keep them to development
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
    redirect_slashes=False,
)


class BodySizeLimitMiddleware:
    """Rejects request bodies over MAX_REQUEST_BYTES before they are parsed or spooled to disk.

    Checks Content-Length up front and also counts streamed (chunked) bodies as they arrive.
    """

    def __init__(self, app, max_bytes: int):
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        too_large = JSONResponse({"detail": f"Request too large (max {self.max_bytes // (1024 * 1024)} MB)."}, status_code=413)
        for name, value in scope.get("headers", []):
            if name == b"content-length":
                try:
                    if int(value) > self.max_bytes:
                        return await too_large(scope, receive, send)
                except ValueError:
                    return await JSONResponse({"detail": "Invalid Content-Length."}, status_code=400)(scope, receive, send)

        received = 0
        response_started = False

        async def limited_receive():
            nonlocal received
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > self.max_bytes:
                    raise _BodyTooLarge()
            return message

        async def tracking_send(message):
            nonlocal response_started
            if message["type"] == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, limited_receive, tracking_send)
        except _BodyTooLarge:
            if not response_started:
                await too_large(scope, receive, send)


class _BodyTooLarge(Exception):
    pass


class SecurityHeadersMiddleware:
    """Baseline hardening headers on every API response."""

    HEADERS = [
        (b"x-content-type-options", b"nosniff"),
        (b"x-frame-options", b"DENY"),
        (b"referrer-policy", b"no-referrer"),
        (b"cross-origin-opener-policy", b"same-origin"),
    ]

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                message.setdefault("headers", [])
                message["headers"] = list(message["headers"]) + self.HEADERS
                if settings.is_production:
                    message["headers"].append((b"strict-transport-security", b"max-age=31536000; includeSubDomains"))
            await send(message)

        await self.app(scope, receive, send_with_headers)


# ── CORS ──
# Exact origins only (never "*"), because the web app authenticates with a cookie. The Vite dev proxy makes
# the web app same-origin, and the Chrome extension's service worker is exempt from CORS through its
# host_permissions, so neither needs an entry beyond the configured frontend origins.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", CSRF_HEADER],
    expose_headers=["Content-Disposition", "Retry-After"],
    max_age=600,
)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(BodySizeLimitMiddleware, max_bytes=settings.MAX_REQUEST_BYTES)

# ── API Routes (/api/v1/...) ──
# Routers used to be mounted a second time at the root ("/scans", "/admin", ...) as browser shortcuts.
# Every client (web app, extension, scripts) uses /api/v1, so the duplicate surface was removed.
app.include_router(auth.router,      prefix=settings.API_V1_STR)
app.include_router(scans.router,     prefix=settings.API_V1_STR)
app.include_router(trends.router,    prefix=settings.API_V1_STR)
app.include_router(export.router,    prefix=settings.API_V1_STR)
app.include_router(metrics.router,   prefix=settings.API_V1_STR)
app.include_router(assistant.router, prefix=settings.API_V1_STR)
app.include_router(admin.router,     prefix=settings.API_V1_STR)

@app.get("/")
def root():
    # Health check used by the Chrome extension popup
    return {"app": settings.PROJECT_NAME, "status": "online", "api": settings.API_V1_STR}

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="127.0.0.1", port=8500, reload=True)
