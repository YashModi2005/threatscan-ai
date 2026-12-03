import uuid
import os
import json
import time
import hmac
import hashlib
import smtplib
import string
import secrets
import bcrypt as _bcrypt
from dotenv import load_dotenv
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.concurrency import run_in_threadpool
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

_backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_env_path = os.path.join(_backend_dir, ".env")
if os.path.exists(_env_path):
    load_dotenv(_env_path)
load_dotenv()

from app.core import rate_limit
from app.core.config import settings
from app.core.database import get_db
from app.core.state_store import store
from app.core.security import (
    CSRF_HEADER, CSRF_VALUE,
    create_access_token, decode_access_token, revoke_token, session_id, session_revoked,
    set_session_cookie, clear_session_cookie,
    effective_role, get_current_user,
)
from app.models.user import User
from app.schemas.auth import (
    RegisterRequest, EmailLoginRequest,
    SendEmailOTPRequest, VerifyEmailOTPRequest,
    GoogleAuthRequest, TokenResponse, UserResponse
)
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["Auth"])

# Email codes live in the shared security store: they survive restarts and work across workers.
# Only an HMAC of the code is stored, so a leaked store entry doesn't reveal a usable code.
OTP_TTL_SECONDS = 300
OTP_MAX_ATTEMPTS = 5


def _otp_digest(email: str, code: str) -> str:
    return hmac.new(settings.SECRET_KEY.encode(), f"{email}:{code}".encode(), hashlib.sha256).hexdigest()

def hash_password(password: str) -> str:
    return _bcrypt.hashpw(password.encode(), _bcrypt.gensalt()).decode()

def verify_password(plain: str, hashed: str) -> bool:
    try:
        return _bcrypt.checkpw(plain.encode(), hashed.encode())
    except Exception:
        return False

# Checked when the account doesn't exist, so a login takes the same time either way (no account enumeration by timing)
_DUMMY_HASH = hash_password(secrets.token_hex(16))

def generate_otp(length: int = 6) -> str:
    return ''.join(secrets.choice(string.digits) for _ in range(length))

def send_email_otp(to_email: str, otp: str, name: str = "User") -> bool:
    """Send OTP via Gmail SMTP (port 587 with TLS). Credentials loaded from .env/settings."""
    smtp_server = os.getenv("SMTP_SERVER", settings.SMTP_SERVER) or "smtp.gmail.com"
    smtp_port = int(os.getenv("SMTP_PORT", settings.SMTP_PORT) or 587)
    smtp_user = os.getenv("SMTP_USER", settings.SMTP_USER) or os.getenv("SMTP_EMAIL", "")
    raw_password = os.getenv("SMTP_PASSWORD", settings.SMTP_PASSWORD) or os.getenv("SMTP_EMAIL_PASSWORD", "")

    # Strip spaces from Gmail App Passwords
    smtp_password = raw_password.replace(" ", "").strip()

    if not smtp_user or not smtp_password:
        if settings.is_production:
            print("[SMTP] Not configured: cannot deliver verification codes in production.")
            return False
        # Dev mode: print OTP to console
        print(f"\n{'='*50}")
        print(f"[DEV MODE - GMAIL OTP] Verification code for {to_email}: {otp}")
        print(f"Set SMTP_USER and SMTP_PASSWORD in .env for real Gmail delivery.")
        print(f"{'='*50}\n")
        return True

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = f"ThreatScan AI — Verification Code: {otp}"
        msg["From"] = f"ThreatScan AI <{smtp_user}>"
        msg["To"] = to_email

        html = f"""
        <div style="font-family:'Segoe UI',Roboto,Helvetica,Arial,sans-serif;max-width:480px;margin:auto;background:#0F172A;color:#E2E8F0;padding:32px;border-radius:16px;border:1px solid #1E293B">
          <div style="text-align:center;margin-bottom:24px">
            <h2 style="color:#3B82F6;margin:0 0 4px;font-size:22px;font-weight:700">🛡️ ThreatScan AI</h2>
            <p style="color:#94A3B8;margin:0;font-size:13px">Account Email Verification</p>
          </div>
          <div style="background:#1E293B;border-radius:12px;padding:24px;text-align:center;margin-bottom:24px;border:1px solid #334155">
            <p style="font-size:14px;color:#CBD5E1;margin:0 0 12px">Hi <strong>{_html_escape(name)}</strong>,</p>
            <p style="font-size:13px;color:#94A3B8;margin:0 0 20px">Your 6-digit email verification OTP is:</p>
            <div style="background:#090D16;border:2px dashed #3B82F6;border-radius:10px;padding:16px;display:inline-block;margin:8px 0">
              <span style="font-size:36px;font-weight:800;color:#60A5FA;letter-spacing:10px;font-family:monospace">{otp}</span>
            </div>
            <p style="font-size:12px;color:#F43F5E;margin:16px 0 0">⏱️ Code expires in <strong>5 minutes</strong></p>
          </div>
          <p style="font-size:11px;color:#64748B;text-align:center;margin:0">If you did not initiate this request, please ignore this email.</p>
        </div>
        """
        msg.attach(MIMEText(html, "html"))

        with smtplib.SMTP(smtp_server, smtp_port, timeout=10) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(smtp_user, smtp_password)
            server.sendmail(smtp_user, to_email, msg.as_string())

        print(f"[Gmail SMTP] Verification OTP sent to {to_email}")
        return True
    except Exception as e:
        print(f"[Gmail SMTP Error] Failed to send email to {to_email}: {e}")
        if not settings.is_production:
            # Development convenience only; production logs must not be a way around email ownership
            print(f"\n[DEV FALLBACK] OTP for {to_email}: {otp}\n")
            return True
        return False


def _html_escape(value: str) -> str:
    """The display name is user-supplied and goes into the email body."""
    import html as _html
    return _html.escape(value or "")


def _session(user: User, request: Request, response: Response) -> TokenResponse:
    """Issue a session: HttpOnly cookie for the web app, token in the body for the extension and API clients."""
    token = create_access_token(user.id)
    set_session_cookie(response, token)
    # The web app identifies itself with the CSRF header and never needs the raw token, so it isn't exposed to page scripts
    is_web_app = request.headers.get(CSRF_HEADER) == CSRF_VALUE
    return TokenResponse(
        access_token="" if is_web_app else token,
        user_id=user.id,
        display_name=user.display_name,
        phone_or_email=user.phone_or_email,
        user_role=effective_role(user),
    )


# ──────────────────────────────────────────────────
# PROVIDERS (which sign-in methods this server supports)
# ──────────────────────────────────────────────────
@router.get("/providers")
async def auth_providers():
    return {
        "firebase": bool(settings.firebase_project_id),
        "google_client_id": settings.GOOGLE_CLIENT_ID or None,
        "demo_google": settings.demo_google_enabled,
    }


# ──────────────────────────────────────────────────
# GMAIL OTP — SEND & VERIFY (POST /auth/send-otp & POST /auth/verify-otp)
# ──────────────────────────────────────────────────
@router.post("/send-otp")
async def send_email_otp_endpoint(req: SendEmailOTPRequest, request: Request, db: AsyncSession = Depends(get_db)):
    email = req.email.strip().lower()
    if not email or "@" not in email or len(email) > 100:
        raise HTTPException(status_code=400, detail="Invalid email address.")

    await rate_limit.hit(f"otp-send-ip:{rate_limit.client_ip(request)}", settings.RATE_LIMIT_OTP_SEND_PER_IP,
                         "Too many verification codes requested. Please wait and try again.")
    await rate_limit.hit(f"otp-send-email:{email}", settings.RATE_LIMIT_OTP_SEND_PER_EMAIL,
                         "Too many verification codes requested for this address. Please wait and try again.")

    # Check if user already exists in DB
    stmt = select(User).where(User.phone_or_email == email)
    existing_user = (await db.execute(stmt)).scalar_one_or_none()

    otp = generate_otp(6)
    # Only a password chosen in this request is applied on verification; an existing one is left untouched
    hashed_pw = hash_password(req.password) if req.password else None
    name = req.display_name.strip()[:100] if (req.display_name and req.display_name.strip()) else (existing_user.display_name if existing_user else email.split("@")[0])

    # A new code replaces the old one and starts a fresh attempt budget
    record = {"code": _otp_digest(email, otp), "full_name": name, "password_hash": hashed_pw}
    await store.set(f"otp:{email}", json.dumps(record), OTP_TTL_SECONDS)
    await store.delete(f"otp-attempts:{email}")

    if not await run_in_threadpool(send_email_otp, email, otp, name):
        await store.delete(f"otp:{email}")
        raise HTTPException(status_code=502, detail="We couldn't send the verification email. Please try again later.")

    smtp_user = os.getenv("SMTP_USER", settings.SMTP_USER) or os.getenv("SMTP_EMAIL", "")
    raw_pass = os.getenv("SMTP_PASSWORD", settings.SMTP_PASSWORD) or os.getenv("SMTP_EMAIL_PASSWORD", "")
    has_smtp = bool(smtp_user and raw_pass.replace(" ", "").strip())

    # Same response whether or not the account exists (no account enumeration)
    resp = {
        "message": f"Verification OTP code sent to {email}",
        "email": email,
    }
    # Security: the OTP is never returned for real deliveries. Local test scripts can opt in explicitly with
    # EXPOSE_DEV_OTP=true while SMTP is unconfigured (never in production); otherwise the dev-mode code is
    # only printed to the server console.
    if not has_smtp and not settings.is_production and os.getenv("EXPOSE_DEV_OTP", "").lower() == "true":
        resp["demo_otp"] = otp

    return resp


@router.post("/verify-otp", response_model=TokenResponse)
async def verify_email_otp_endpoint(req: VerifyEmailOTPRequest, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    email = req.email.strip().lower()
    otp = req.otp.strip()

    await rate_limit.hit(f"otp-verify-ip:{rate_limit.client_ip(request)}", settings.RATE_LIMIT_OTP_VERIFY_PER_IP)

    expired = HTTPException(status_code=400, detail="OTP expired or not requested. Please request a new OTP.")
    too_many = HTTPException(status_code=400, detail="Too many incorrect attempts. Please request a new code.")
    raw = await store.get(f"otp:{email}")
    if not raw:
        raise expired

    # Brute-force guard: the attempt is counted atomically *before* the comparison, so even concurrent
    # guesses get at most OTP_MAX_ATTEMPTS comparisons per code
    attempts, _ = await store.incr(f"otp-attempts:{email}", OTP_TTL_SECONDS)
    if attempts > OTP_MAX_ATTEMPTS:
        await store.delete(f"otp:{email}")
        raise too_many
    expected = json.loads(raw)["code"]
    if not secrets.compare_digest(expected, _otp_digest(email, otp)):
        if attempts >= OTP_MAX_ATTEMPTS:
            await store.delete(f"otp:{email}")
            raise too_many
        raise HTTPException(status_code=400, detail="Invalid OTP verification code. Please check your email and try again.")

    # Single use: only one request can consume the code, and it must still be the code we just checked
    consumed = await store.pop(f"otp:{email}")
    if not consumed or json.loads(consumed)["code"] != expected:
        raise expired
    await store.delete(f"otp-attempts:{email}")
    registration_data = json.loads(consumed)

    # Check if user exists in DB
    stmt = select(User).where(User.phone_or_email == email)
    user = (await db.execute(stmt)).scalar_one_or_none()

    if not user:
        user_id = f"usr_{uuid.uuid4().hex[:10]}"
        user = User(
            id=user_id,
            phone_or_email=email,
            display_name=registration_data.get("full_name") or email.split("@")[0],
            auth_provider="email",
            hashed_password=registration_data.get("password_hash"),
            is_verified=True
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    else:
        if not user.is_verified:
            # A password set before the address was proven may belong to someone else (dev /register)
            user.hashed_password = None
        user.is_verified = True
        if registration_data.get("password_hash"):
            user.hashed_password = registration_data.get("password_hash")
        await db.commit()
        await db.refresh(user)

    await rate_limit.reset(f"login-fail:{email}")  # proving inbox ownership lifts a password lockout
    return _session(user, request, response)


# ──────────────────────────────────────────────────
# REGISTER (Direct Email + Password, development only)
# ──────────────────────────────────────────────────
@router.post("/register", response_model=TokenResponse)
async def register(req: RegisterRequest, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    # This path never proves the caller owns the address. The web app registers through /send-otp + /verify-otp.
    if settings.is_production:
        raise HTTPException(status_code=403, detail="Register with email verification instead.")

    email = req.email.strip().lower()
    await rate_limit.hit(f"otp-send-ip:{rate_limit.client_ip(request)}", settings.RATE_LIMIT_OTP_SEND_PER_IP)

    # Check duplicate
    stmt = select(User).where(User.phone_or_email == email)
    existing = (await db.execute(stmt)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists. Please sign in.")

    user_id = f"usr_{uuid.uuid4().hex[:10]}"
    user = User(
        id=user_id,
        phone_or_email=email,
        display_name=req.display_name.strip()[:100],
        auth_provider="email",
        hashed_password=hash_password(req.password),
        # Unverified: an ADMIN_EMAILS address registered this way does NOT get admin rights
        is_verified=False
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return _session(user, request, response)


async def _password_login(email: str, password: str, request: Request, db: AsyncSession) -> User:
    """Shared by /login and /token: per-IP throttle, per-account lockout, constant-time on unknown accounts."""
    await rate_limit.hit(f"login-ip:{rate_limit.client_ip(request)}", settings.RATE_LIMIT_LOGIN_PER_IP)
    # Every attempt is counted before the password check (so concurrent guesses can't exceed the limit) and
    # the count is cleared on success. Counted for unknown emails too: a lockout reveals nothing about accounts.
    fail_key = f"login-fail:{email}"
    await rate_limit.hit(fail_key, settings.RATE_LIMIT_LOGIN_FAILURES_PER_ACCOUNT,
                         "Too many failed sign-in attempts for this account. Try again later, or sign in with an email code.")

    user = (await db.execute(select(User).where(User.phone_or_email == email))).scalar_one_or_none()
    # bcrypt is slow on purpose: keep it off the event loop
    ok = await run_in_threadpool(verify_password, password, user.hashed_password if (user and user.hashed_password) else _DUMMY_HASH)
    if not (user and user.hashed_password and ok):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    await rate_limit.reset(fail_key)
    return user


# ──────────────────────────────────────────────────
# SWAGGER UI OAUTH2 TOKEN ENDPOINT (POST /auth/token)
# ──────────────────────────────────────────────────
@router.post("/token")
async def swagger_token_login(request: Request, form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    user = await _password_login(form_data.username.strip().lower(), form_data.password, request, db)
    return {"access_token": create_access_token(user.id), "token_type": "bearer"}


# ──────────────────────────────────────────────────
# LOGIN (Email + Password)
# ──────────────────────────────────────────────────
@router.post("/login", response_model=TokenResponse)
async def login(req: EmailLoginRequest, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    user = await _password_login(req.email.strip().lower(), req.password, request, db)
    return _session(user, request, response)


# ──────────────────────────────────────────────────
# LOGOUT (revokes the token and clears the cookie)
# ──────────────────────────────────────────────────
@router.post("/logout")
async def logout(request: Request, response: Response):
    auth_header = request.headers.get("authorization", "")
    bearer = auth_header[7:].strip() if auth_header.lower().startswith("bearer ") else ""
    # Revoke every session presented, so a request carrying both a bearer token and the cookie signs out both
    for token in {bearer, request.cookies.get(settings.SESSION_COOKIE_NAME) or ""} - {""}:
        payload = await decode_access_token(token)
        if payload:
            await revoke_token(payload)
    clear_session_cookie(response)
    return {"message": "Signed out"}


async def _find_or_create(db: AsyncSession, identifier: str, name: str, provider: str) -> User:
    user = (await db.execute(select(User).where(User.phone_or_email == identifier))).scalar_one_or_none()
    if not user:
        user = User(
            id=f"usr_{uuid.uuid4().hex[:10]}",
            phone_or_email=identifier,
            display_name=(name or identifier)[:100],
            auth_provider=provider,
            is_verified=True,
        )
        db.add(user)
    elif not user.is_verified:
        # The provider just proved ownership; drop a password set before the address was proven (dev /register)
        user.hashed_password = None
        user.is_verified = True
    await db.commit()
    await db.refresh(user)
    return user


# ──────────────────────────────────────────────────
# GOOGLE (raw Google ID token from Google Identity Services)
# ──────────────────────────────────────────────────
@router.post("/google", response_model=TokenResponse)
async def google_auth(req: GoogleAuthRequest, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    if req.id_token == "mock-google-token":
        # Shared demo account: development only, and only when explicitly enabled
        if not settings.demo_google_enabled:
            raise HTTPException(status_code=403, detail="Demo sign-in is disabled. Sign in with your own account.")
        user = await _find_or_create(db, "demo.user@gmail.com", "Google Demo User", "google")
        return _session(user, request, response)

    if not settings.GOOGLE_CLIENT_ID:
        raise HTTPException(status_code=503, detail="Google sign-in is not configured on this server.")
    try:
        from google.oauth2 import id_token as google_id_token
        from google.auth.transport import requests as google_requests
        idinfo = await run_in_threadpool(
            google_id_token.verify_oauth2_token, req.id_token, google_requests.Request(), settings.GOOGLE_CLIENT_ID
        )
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid Google token.")
    email = (idinfo.get("email") or "").strip().lower()
    if not email or not idinfo.get("email_verified"):
        raise HTTPException(status_code=401, detail="Your Google account email is not verified.")
    user = await _find_or_create(db, email, idinfo.get("name") or email.split("@")[0], "google")
    return _session(user, request, response)


# ──────────────────────────────────────────────────
# GET CURRENT USER (also renews the session cookie)
# ──────────────────────────────────────────────────
@router.get("/me", response_model=UserResponse)
async def get_me(request: Request, response: Response, current_user: User = Depends(get_current_user)):
    payload = getattr(request.state, "token_payload", {}) or {}
    if getattr(request.state, "via_cookie", False) and payload.get("iat"):
        # Sliding session: an active user gets a fresh cookie once half the lifetime has passed
        age = time.time() - float(payload["iat"])
        if age > settings.ACCESS_TOKEN_EXPIRE_MINUTES * 30:
            # Same session id (the jti for pre-upgrade tokens), so a logout that races with this renewal revokes it too
            sid = session_id(payload)
            fresh = create_access_token(current_user.id, sid=sid)
            # Checked after minting: a logout that landed meanwhile on any worker never gets a live cookie back
            if not await session_revoked(sid):
                set_session_cookie(response, fresh)
    return UserResponse(
        id=current_user.id,
        phone_or_email=current_user.phone_or_email,
        display_name=current_user.display_name,
        auth_provider=current_user.auth_provider,
        user_role=effective_role(current_user)
    )


# ──────────────────────────────────────────────────
# FIREBASE (Google popup and phone SMS sign-in from the web app)
# ──────────────────────────────────────────────────
class FirebaseAuthRequest(BaseModel):
    id_token: str
    provider: str = "google"   # informational only; identity comes from the verified token
    phone_or_email: str = ""   # ignored: never trusted
    display_name: str = ""

@router.post("/firebase", response_model=TokenResponse)
async def firebase_auth(req: FirebaseAuthRequest, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    """Verify a Firebase ID token (signature, issuer, audience, expiry) and sign in the identity it proves."""
    project_id = settings.firebase_project_id
    if not project_id:
        raise HTTPException(status_code=503, detail="Firebase sign-in is not configured on this server.")
    try:
        from google.oauth2 import id_token as google_id_token
        from google.auth.transport import requests as google_requests
        decoded = await run_in_threadpool(
            google_id_token.verify_firebase_token, req.id_token, google_requests.Request(), project_id
        )
        if not decoded:
            raise ValueError("empty token")
    except Exception as e:
        print(f"[Firebase] Token verification failed: {type(e).__name__}")
        raise HTTPException(status_code=401, detail="Invalid or expired sign-in token.")

    email = (decoded.get("email") or "").strip().lower()
    phone = (decoded.get("phone_number") or "").strip()
    if email:
        # Firebase also issues tokens for unverified email/password accounts; those must not claim an address
        if not decoded.get("email_verified"):
            raise HTTPException(status_code=401, detail="This email address has not been verified.")
        identifier, provider = email, "google"
    elif phone:
        identifier, provider = phone, "phone"
    else:
        raise HTTPException(status_code=401, detail="Sign-in token has no email or phone number.")

    name = decoded.get("name") or req.display_name.strip() or identifier
    user = await _find_or_create(db, identifier, name, provider)
    return _session(user, request, response)
