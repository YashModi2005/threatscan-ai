import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

_backend_dir: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_env_path: str = os.path.join(_backend_dir, ".env")
if os.path.exists(_env_path):
    load_dotenv(_env_path)
load_dotenv()

class Settings(BaseSettings):
    PROJECT_NAME: str = "ThreatScan AI"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "threatscan-ai-super-secret-key-change-in-production-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    
    # Database - dynamically resolve to backend/threatscan.db
    DATABASE_URL: str = f"sqlite+aiosqlite:///{os.path.join(_backend_dir, 'threatscan.db').replace(chr(92), '/')}"
    
    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:5200",
        "http://127.0.0.1:5200",
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000"
    ]
    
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

settings = Settings()
