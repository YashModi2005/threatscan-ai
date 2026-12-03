import datetime
import os
import secrets
import jwt
from typing import Optional
from fastapi import Depends, HTTPException, Request, Response, status
from fastapi.security import OAuth2PasswordBearer, HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.core.database import get_db
from app.core.state_store import store
from app.models.user import User

http_bearer_scheme = HTTPBearer(auto_error=False)
# Only here so Swagger UI offers its "Authorize" password flow; the token still arrives as a Bearer header.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_STR}/auth/token", auto_error=False)

# Browser requests authenticated by the session cookie must carry this header on state-changing methods.
# A cross-site page cannot add custom headers without a CORS preflight, which the origin allowlist refuses.
CSRF_HEADER = "X-Requested-With"
CSRF_VALUE = "ThreatScan"
_SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


# ── Tokens ───────────────────────────────────────────────────────────────
# Every token carries a session id (`sid`). Renewal keeps the sid, and logout revokes the sid, so a token
# renewed concurrently with a logout is revoked too.
def create_access_token(user_id: str, expires_delta: Optional[datetime.timedelta] = None, sid: Optional[str] = None) -> str:
    now = datetime.datetime.now(datetime.timezone.utc)
    expire = now + (expires_delta or datetime.timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode = {"sub": user_id, "iat": now, "exp": expire, "jti": secrets.token_hex(16), "sid": sid or secrets.token_hex(16)}
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def session_id(payload: dict) -> Optional[str]:
    return payload.get("sid") or payload.get("jti")  # tokens issued before sids existed: the jti is the session


# Allowance for clock differences between workers/hosts and for a request in flight
_CLOCK_SLACK = 60


async def revoke_token(payload: dict) -> None:
    sid = session_id(payload)
    if sid:
        # Every token decode_access_token accepts expires within one lifetime of its iat (<= now), and /me
        # re-checks revocation after minting, so this record outlives every token of the session.
        await store.set(f"revoked:{sid}", "1", settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60 + _CLOCK_SLACK)


async def session_revoked(sid: Optional[str]) -> bool:
    return not sid or bool(await store.get(f"revoked:{sid}"))


async def decode_access_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM],
                             options={"require": ["exp", "iat", "sub"]})
    except jwt.PyJWTError:
        return None
    # A token may not outlive the configured lifetime (e.g. issued before it was shortened): that bound is
    # what lets a revocation record of one lifetime cover every token of the session.
    if float(payload["exp"]) - float(payload["iat"]) > settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60 + _CLOCK_SLACK:
        return None
    if await session_revoked(session_id(payload)):
        return None
    return payload


# ── Session cookie ───────────────────────────────────────────────────────
def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        settings.SESSION_COOKIE_NAME, token,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        httponly=True, secure=settings.cookie_secure, samesite=settings.COOKIE_SAMESITE, path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(
        settings.SESSION_COOKIE_NAME, path="/",
        httponly=True, secure=settings.cookie_secure, samesite=settings.COOKIE_SAMESITE,
    )


# ── Roles ────────────────────────────────────────────────────────────────
def admin_emails() -> set[str]:
    # The legacy defaults are kept only in development so existing local admin accounts keep working.
    default = "" if settings.is_production else "admin@threatscan.ai,admin@example.com"
    return {e.strip().lower() for e in os.getenv("ADMIN_EMAILS", default).split(",") if e.strip()}


def effective_role(user: User) -> str:
    """DB role 'admin', or an ADMIN_EMAILS address the account has proven it owns (verified)."""
    role = (getattr(user, "user_role", None) or "analyst")
    if role.lower() == "admin":
        return "admin"
    if getattr(user, "is_verified", False) and (user.phone_or_email or "").lower() in admin_emails():
        return "admin"
    return role


# ── Request authentication ───────────────────────────────────────────────
def _unauthorized(detail: str) -> HTTPException:
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail, headers={"WWW-Authenticate": "Bearer"})


async def authenticate(request: Request, bearer_token: Optional[str], db: AsyncSession) -> User:
    """Bearer header (extension, API clients) or the HttpOnly session cookie (web app)."""
    token, via_cookie = bearer_token, False
    if not token:
        token = request.cookies.get(settings.SESSION_COOKIE_NAME)
        via_cookie = bool(token)
    if not token:
        raise _unauthorized("Authentication required. Please sign in.")

    if via_cookie and request.method not in _SAFE_METHODS and request.headers.get(CSRF_HEADER) != CSRF_VALUE:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Request rejected: missing CSRF header.")

    payload = await decode_access_token(token)
    if not payload:
        raise _unauthorized("Your session has expired. Please sign in again.")

    user = (await db.execute(select(User).where(User.id == payload["sub"]))).scalar_one_or_none()
    if not user:
        # No auto-provisioning: a token for a deleted account must not recreate it.
        raise _unauthorized("Your session is no longer valid. Please sign in again.")

    request.state.token_payload = payload
    request.state.via_cookie = via_cookie
    return user


async def get_current_user(
    request: Request,
    bearer_creds: Optional[HTTPAuthorizationCredentials] = Depends(http_bearer_scheme),
    _swagger_token: Optional[str] = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    return await authenticate(request, bearer_creds.credentials if bearer_creds else None, db)


async def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    """Rejects non-admins with 403."""
    if effective_role(current_user) != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access forbidden: Administrator privileges required.")
    return current_user
