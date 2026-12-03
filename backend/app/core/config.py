import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

_backend_dir: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_env_path: str = os.path.join(_backend_dir, ".env")
if os.path.exists(_env_path):
    load_dotenv(_env_path)
load_dotenv()

_DEFAULT_SECRET = "threatscan-ai-super-secret-key-change-in-production-2026"
_DEV_ORIGINS = "http://localhost:5200,http://127.0.0.1:5200,http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000"


class Settings(BaseSettings):
    PROJECT_NAME: str = "ThreatScan AI"
    API_V1_STR: str = "/api/v1"
    # "development" or "production". Production turns on strict cookies, CORS and auth rules.
    ENVIRONMENT: str = "development"

    SECRET_KEY: str = _DEFAULT_SECRET
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 12  # 12 hours; renewed while the user stays active

    # Database - dynamically resolve to backend/threatscan.db
    DATABASE_URL: str = f"sqlite+aiosqlite:///{os.path.join(_backend_dir, 'threatscan.db').replace(chr(92), '/')}"

    # CORS: comma-separated exact origins. Empty means the dev defaults in development and none in production.
    CORS_ORIGINS: str = ""

    # Session cookie (web app). The Chrome extension keeps using a Bearer token.
    SESSION_COOKIE_NAME: str = "threatscan_session"
    COOKIE_SECURE: str = ""          # "true"/"false"; empty means true in production
    COOKIE_SAMESITE: str = "strict"

    # Rate limits, "<count>/<seconds>"
    RATE_LIMIT_LOGIN_PER_IP: str = "30/300"
    RATE_LIMIT_LOGIN_FAILURES_PER_ACCOUNT: str = "5/900"   # then the account is locked for the rest of the window
    RATE_LIMIT_OTP_SEND_PER_EMAIL: str = "3/600"
    RATE_LIMIT_OTP_SEND_PER_IP: str = "10/600"
    RATE_LIMIT_OTP_VERIFY_PER_IP: str = "30/600"
    RATE_LIMIT_SCANS_PER_USER: str = "60/60"
    RATE_LIMIT_ASSISTANT_PER_USER: str = "20/60"

    # Uploads and scan input
    MAX_REQUEST_BYTES: int = 12 * 1024 * 1024
    MAX_QR_UPLOAD_BYTES: int = 5 * 1024 * 1024
    MAX_QR_IMAGE_PIXELS: int = 25_000_000          # e.g. 5000 x 5000
    MAX_SCAN_TEXT_CHARS: int = 100_000

    # Shared security state (revocations, rate limits, email codes): "redis", "database" or "memory".
    # Empty: redis when REDIS_URL is set, otherwise the database.
    SECURITY_STORE: str = ""
    REDIS_URL: str = ""

    # Identity providers
    GOOGLE_CLIENT_ID: str = ""
    FIREBASE_PROJECT_ID: str = ""
    FIREBASE_REQUIRED: str = "true"    # production refuses to start without Firebase unless this is "false"
    ALLOW_DEMO_GOOGLE_AUTH: str = ""   # "true" enables the shared demo account; refused in production

    # Cache
    RDAP_CACHE_EXPIRE_SECONDS: int = 86400  # 24 hours

    # Gmail SMTP Configuration
    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    # Admin Security
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = ""

    class Config:
        env_file = _env_path
        extra = "ignore"

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.strip().lower() == "production"

    @property
    def cors_origins(self) -> list[str]:
        raw = self.CORS_ORIGINS or ("" if self.is_production else _DEV_ORIGINS)
        # Accept both "a,b" and the older JSON-list form '["a","b"]'; "*" is never honoured
        items = [o.strip().strip("[]\"' ").rstrip("/") for o in raw.split(",")]
        return [o for o in items if o and o != "*"]

    @property
    def cookie_secure(self) -> bool:
        return self.COOKIE_SECURE.strip().lower() == "true" if self.COOKIE_SECURE.strip() else self.is_production

    @property
    def demo_google_enabled(self) -> bool:
        return not self.is_production and self.ALLOW_DEMO_GOOGLE_AUTH.strip().lower() == "true"

    @property
    def security_store(self) -> str:
        return (self.SECURITY_STORE.strip().lower() or ("redis" if self.REDIS_URL.strip() else "database"))

    @property
    def firebase_project_id(self) -> str:
        if self.FIREBASE_PROJECT_ID.strip():
            return self.FIREBASE_PROJECT_ID.strip()
        cred_path = os.getenv("FIREBASE_CREDENTIALS_JSON", "").strip()
        if cred_path and os.path.isfile(cred_path):
            try:
                import json
                with open(cred_path, encoding="utf-8") as f:
                    return (json.load(f).get("project_id") or "").strip()
            except (OSError, ValueError):
                return ""
        return ""


def production_problems(s: Settings) -> list[str]:
    """Configuration that is unsafe in production. Messages name settings, never their values."""
    problems = []
    if s.SECRET_KEY == _DEFAULT_SECRET or len(s.SECRET_KEY) < 32:
        problems.append("SECRET_KEY must be a random value of at least 32 characters.")
    for origin in s.cors_origins:
        if not origin.startswith("https://") or "localhost" in origin or "127.0.0.1" in origin:
            problems.append("CORS_ORIGINS may only list public https:// origins.")
            break
    if not s.cookie_secure:
        problems.append("COOKIE_SECURE cannot be false: session cookies must be HTTPS-only.")
    if s.COOKIE_SAMESITE.strip().lower() not in ("strict", "lax"):
        problems.append("COOKIE_SAMESITE must be strict or lax.")
    if s.security_store not in ("redis", "database"):
        problems.append("SECURITY_STORE must be redis or database (memory is not shared or persistent).")
    if s.security_store == "redis" and not s.REDIS_URL.strip():
        problems.append("SECURITY_STORE=redis requires REDIS_URL.")
    if s.ALLOW_DEMO_GOOGLE_AUTH.strip().lower() == "true":
        problems.append("ALLOW_DEMO_GOOGLE_AUTH must not be set in production.")
    if os.getenv("EXPOSE_DEV_OTP", "").strip().lower() == "true":
        problems.append("EXPOSE_DEV_OTP must not be set in production.")
    if os.getenv("FORWARDED_ALLOW_IPS", "").strip() == "*":
        problems.append("FORWARDED_ALLOW_IPS='*' lets any client spoof its IP; list your proxy addresses.")
    if s.FIREBASE_REQUIRED.strip().lower() != "false" and not s.firebase_project_id:
        problems.append("Firebase is not configured: set FIREBASE_PROJECT_ID (or FIREBASE_CREDENTIALS_JSON), "
                        "or FIREBASE_REQUIRED=false to run with email sign-in only.")
    smtp_user = os.getenv("SMTP_USER", s.SMTP_USER) or os.getenv("SMTP_EMAIL", "")
    smtp_pass = os.getenv("SMTP_PASSWORD", s.SMTP_PASSWORD) or os.getenv("SMTP_EMAIL_PASSWORD", "")
    if not smtp_user.strip() or not smtp_pass.replace(" ", ""):
        problems.append("SMTP_USER and SMTP_PASSWORD are required to deliver verification codes.")
    return problems


settings = Settings()

if settings.is_production:
    _problems = production_problems(settings)
    if _problems:
        raise RuntimeError("Unsafe production configuration (see SECURITY.md):\n  - " + "\n  - ".join(_problems))
elif settings.SECRET_KEY == _DEFAULT_SECRET:
    # The default key is public in this repository: anyone could forge login tokens with it.
    print("[SECURITY WARNING] SECRET_KEY is the public default. Set a random SECRET_KEY in backend/.env "
          "(e.g. python -c \"import secrets; print(secrets.token_hex(32))\").")
