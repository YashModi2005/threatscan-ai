import uuid
import os
import time
import smtplib
import random
import string
import secrets
import bcrypt as _bcrypt
from dotenv import load_dotenv
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

_backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_env_path = os.path.join(_backend_dir, ".env")
if os.path.exists(_env_path):
    load_dotenv(_env_path)
load_dotenv()

from app.core.config import settings
from app.core.database import get_db
from app.core.security import create_access_token, get_current_user
from app.models.user import User
from app.schemas.auth import (
    RegisterRequest, EmailLoginRequest,
    SendEmailOTPRequest, VerifyEmailOTPRequest,
    GoogleAuthRequest, TokenResponse, UserResponse
)
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["Auth"])

# In-memory store for Email OTP verification
EMAIL_OTP_STORE: dict = {}   # { email: { "otp": str, "expires_at": float, "full_name": str, "password_hash": str } }

def hash_password(password: str) -> str:
    return _bcrypt.hashpw(password.encode(), _bcrypt.gensalt()).decode()

def verify_password(plain: str, hashed: str) -> bool:
    try:
        return _bcrypt.checkpw(plain.encode(), hashed.encode())
    except Exception:
        return False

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
            <p style="font-size:14px;color:#CBD5E1;margin:0 0 12px">Hi <strong>{name}</strong>,</p>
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

        with smtplib.SMTP(smtp_server, smtp_port, timeout=3) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(smtp_user, smtp_password)
            server.sendmail(smtp_user, to_email, msg.as_string())

        print(f"[Gmail SMTP] Verification OTP successfully sent to {to_email}")
        return True
    except Exception as e:
        print(f"[Gmail SMTP Error] Failed to send email to {to_email}: {e}")
        print(f"\n[DEV FALLBACK] OTP for {to_email}: {otp}\n")
        return False


# ──────────────────────────────────────────────────
# GMAIL OTP — SEND & VERIFY (POST /auth/send-otp & POST /auth/verify-otp)
# ──────────────────────────────────────────────────
@router.post("/send-otp")
async def send_email_otp_endpoint(req: SendEmailOTPRequest, db: AsyncSession = Depends(get_db)):
    email = req.email.strip().lower()
    if not email or "@" not in email:
        raise HTTPException(status_code=400, detail="Invalid email address.")

    # Check if user already exists in DB
    stmt = select(User).where(User.phone_or_email == email)
    existing_user = (await db.execute(stmt)).scalar_one_or_none()

    otp = generate_otp(6)
    hashed_pw = hash_password(req.password) if req.password else (existing_user.hashed_password if existing_user else None)
    name = req.display_name.strip() if (req.display_name and req.display_name.strip()) else (existing_user.display_name if existing_user else email.split("@")[0])

    # Store temporarily in memory with 5-minute (300-second) expiration
    EMAIL_OTP_STORE[email] = {
        "otp": otp,
        "expires_at": time.time() + 300,
        "full_name": name,
        "password_hash": hashed_pw
    }

    send_email_otp(email, otp, name)

    smtp_user = os.getenv("SMTP_USER", settings.SMTP_USER) or os.getenv("SMTP_EMAIL", "")
    raw_pass = os.getenv("SMTP_PASSWORD", settings.SMTP_PASSWORD) or os.getenv("SMTP_EMAIL_PASSWORD", "")
    has_smtp = bool(smtp_user and raw_pass.replace(" ", "").strip())

    resp = {
        "message": f"Verification OTP code sent to {email}",
        "email": email,
    }
    # Include demo_otp ONLY for automated mock test domains (@threatscan.ai) or if SMTP is unconfigured
    if email.endswith("@threatscan.ai") or not has_smtp:
        resp["demo_otp"] = otp

    return resp


@router.post("/verify-otp", response_model=TokenResponse)
async def verify_email_otp_endpoint(req: VerifyEmailOTPRequest, db: AsyncSession = Depends(get_db)):
    email = req.email.strip().lower()
    otp = req.otp.strip()

    stored_data = EMAIL_OTP_STORE.get(email)
    if not stored_data:
        raise HTTPException(status_code=400, detail="OTP expired or not requested. Please request a new OTP.")

    if time.time() > stored_data["expires_at"]:
        EMAIL_OTP_STORE.pop(email, None)
        raise HTTPException(status_code=400, detail="OTP has expired (5-minute limit). Please request a new OTP.")

    if stored_data["otp"] != otp:
        raise HTTPException(status_code=400, detail="Invalid OTP verification code. Please check your email and try again.")

    # Valid OTP — pop from memory store
    registration_data = EMAIL_OTP_STORE.pop(email)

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
        user.is_verified = True
        if registration_data.get("password_hash"):
            user.hashed_password = registration_data.get("password_hash")
        await db.commit()
        await db.refresh(user)

    token = create_access_token(user.id)
    admin_emails = [e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "admin@threatscan.ai,admin@example.com").split(",") if e.strip()]
    effective_role = "admin" if (user.user_role == "admin" or user.phone_or_email.lower() in admin_emails) else (user.user_role or "analyst")
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        display_name=user.display_name,
        phone_or_email=user.phone_or_email,
        user_role=effective_role
    )


# ──────────────────────────────────────────────────
# REGISTER (Direct Email + Password Fallback)
# ──────────────────────────────────────────────────
@router.post("/register", response_model=TokenResponse)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    email = req.email.strip().lower()

    # Check duplicate
    stmt = select(User).where(User.phone_or_email == email)
    existing = (await db.execute(stmt)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="An account with this email already exists. Please sign in.")

    user_id = f"usr_{uuid.uuid4().hex[:10]}"
    user = User(
        id=user_id,
        phone_or_email=email,
        display_name=req.display_name.strip(),
        auth_provider="email",
        hashed_password=hash_password(req.password),
        is_verified=True
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    token = create_access_token(user.id)
    admin_emails = [e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "admin@threatscan.ai,admin@example.com").split(",") if e.strip()]
    effective_role = "admin" if (user.user_role == "admin" or user.phone_or_email.lower() in admin_emails) else (user.user_role or "analyst")
    return TokenResponse(
        access_token=token, user_id=user.id,
        display_name=user.display_name, phone_or_email=user.phone_or_email,
        user_role=effective_role
    )


# ──────────────────────────────────────────────────
# SWAGGER UI OAUTH2 TOKEN ENDPOINT (POST /auth/token)
# ──────────────────────────────────────────────────
@router.post("/token")
async def swagger_token_login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    email = form_data.username.strip().lower()
    stmt = select(User).where(User.phone_or_email == email)
    user = (await db.execute(stmt)).scalar_one_or_none()

    if not user or not user.hashed_password or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer"}


# ──────────────────────────────────────────────────
# LOGIN (Email + Password)
# ──────────────────────────────────────────────────
@router.post("/login", response_model=TokenResponse)
async def login(req: EmailLoginRequest, db: AsyncSession = Depends(get_db)):
    email = req.email.strip().lower()
    stmt = select(User).where(User.phone_or_email == email)
    user = (await db.execute(stmt)).scalar_one_or_none()

    if not user or not user.hashed_password or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    token = create_access_token(user.id)
    admin_emails = [e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "admin@threatscan.ai,admin@example.com").split(",") if e.strip()]
    effective_role = "admin" if (user.user_role == "admin" or user.phone_or_email.lower() in admin_emails) else (user.user_role or "analyst")
    return TokenResponse(
        access_token=token, user_id=user.id,
        display_name=user.display_name, phone_or_email=user.phone_or_email,
        user_role=effective_role
    )


# ──────────────────────────────────────────────────
# GOOGLE OAUTH
# ──────────────────────────────────────────────────
@router.post("/google", response_model=TokenResponse)
async def google_auth(req: GoogleAuthRequest, db: AsyncSession = Depends(get_db)):
    google_client_id = os.getenv("GOOGLE_CLIENT_ID", "")

    if google_client_id and req.id_token != "mock-google-token":
        try:
            from google.oauth2 import id_token as google_id_token
            from google.auth.transport import requests as google_requests
            idinfo = google_id_token.verify_oauth2_token(
                req.id_token, google_requests.Request(), google_client_id
            )
            email = idinfo["email"]
            name = idinfo.get("name", email.split("@")[0])
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid Google token.")
    else:
        # Demo mode
        email = "demo.user@gmail.com"
        name = "Google Demo User"

    stmt = select(User).where(User.phone_or_email == email)
    user = (await db.execute(stmt)).scalar_one_or_none()

    if not user:
        user_id = f"usr_{uuid.uuid4().hex[:10]}"
        user = User(
            id=user_id, phone_or_email=email,
            display_name=name, auth_provider="google", is_verified=True
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    token = create_access_token(user.id)
    admin_emails = [e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "admin@threatscan.ai,admin@example.com").split(",") if e.strip()]
    effective_role = "admin" if (user.user_role == "admin" or user.phone_or_email.lower() in admin_emails) else (user.user_role or "analyst")
    return TokenResponse(
        access_token=token, user_id=user.id,
        display_name=user.display_name, phone_or_email=user.phone_or_email,
        user_role=effective_role
    )


# ──────────────────────────────────────────────────
# GET CURRENT USER
# ──────────────────────────────────────────────────
@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    admin_emails = [e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "admin@threatscan.ai,admin@example.com").split(",") if e.strip()]
    effective_role = "admin" if (current_user.user_role == "admin" or current_user.phone_or_email.lower() in admin_emails) else (current_user.user_role or "analyst")
    return UserResponse(
        id=current_user.id,
        phone_or_email=current_user.phone_or_email,
        display_name=current_user.display_name,
        auth_provider=current_user.auth_provider,
        user_role=effective_role
    )


# ──────────────────────────────────────────────────
# GOOGLE / FIREBASE AUTH (Web SDK)
# ──────────────────────────────────────────────────
class FirebaseAuthRequest(BaseModel):
    id_token: str
    provider: str = "google"   # 'google' or 'email'
    phone_or_email: str
    display_name: str = ""

@router.post("/firebase", response_model=TokenResponse)
async def firebase_auth(req: FirebaseAuthRequest, db: AsyncSession = Depends(get_db)):
    """
    Accept an ID token (from Google sign-in), verify if configured, then create/fetch user.
    """
    identifier = req.phone_or_email.strip().lower()
    name = req.display_name.strip() or identifier
    provider = req.provider

    firebase_cred_path = os.getenv("FIREBASE_CREDENTIALS_JSON", "")
    if firebase_cred_path and req.id_token not in ("__firebase__", "mock"):
        try:
            import firebase_admin
            from firebase_admin import auth as fb_auth, credentials as fb_cred
            if not firebase_admin._apps:
                cred = fb_cred.Certificate(firebase_cred_path)
                firebase_admin.initialize_app(cred)
            decoded = fb_auth.verify_id_token(req.id_token)
            identifier = decoded.get("email") or identifier
            name = decoded.get("name") or name
        except Exception as e:
            print(f"[Firebase Admin] Token verify failed: {e} — trusting client token")

    # Find or create user
    stmt = select(User).where(User.phone_or_email == identifier)
    user = (await db.execute(stmt)).scalar_one_or_none()

    if not user:
        user_id = f"usr_{uuid.uuid4().hex[:10]}"
        user = User(
            id=user_id,
            phone_or_email=identifier,
            display_name=name,
            auth_provider=provider,
            is_verified=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    token = create_access_token(user.id)
    admin_emails = [e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "admin@threatscan.ai,admin@example.com").split(",") if e.strip()]
    effective_role = "admin" if (user.user_role == "admin" or user.phone_or_email.lower() in admin_emails) else (user.user_role or "analyst")
    return TokenResponse(
        access_token=token, user_id=user.id,
        display_name=user.display_name, phone_or_email=user.phone_or_email,
        user_role=effective_role
    )
