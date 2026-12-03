from pydantic import BaseModel, Field, field_validator
from typing import Optional


def _check_new_password(value: Optional[str]) -> Optional[str]:
    """Rules for a password being set. bcrypt only accepts up to 72 bytes (and raises beyond that)."""
    if value is None:
        return value
    if len(value) < 8:
        raise ValueError("Password must be at least 8 characters.")
    if len(value.encode("utf-8")) > 72:
        raise ValueError("Password is too long (maximum 72 bytes).")
    return value


# ── Register ──────────────────────────────────────
class RegisterRequest(BaseModel):
    display_name: str = Field(..., min_length=2, max_length=100, example="Yashu Patel")
    email: str = Field(..., max_length=254, example="yashu@example.com")
    password: str = Field(..., example="secure123")

    _password = field_validator("password")(_check_new_password)

# ── Email Login ───────────────────────────────────
class EmailLoginRequest(BaseModel):
    email: str = Field(..., example="yashu@example.com")
    password: str = Field(..., example="secure123")

# ── Phone OTP ─────────────────────────────────────
class SendOTPRequest(BaseModel):
    phone_number: str = Field(..., example="+919876543210")

class VerifyOTPRequest(BaseModel):
    phone_number: str = Field(..., example="+919876543210")
    otp: str = Field(..., example="123456")

# ── Email OTP ─────────────────────────────────────
class SendEmailOTPRequest(BaseModel):
    email: str = Field(..., example="user@example.com")
    display_name: Optional[str] = Field(None, max_length=100, example="Yash Patel")
    password: Optional[str] = Field(None, example="secure123")

    _password = field_validator("password")(_check_new_password)

class VerifyEmailOTPRequest(BaseModel):
    email: str = Field(..., example="user@example.com")
    otp: str = Field(..., example="123456")

# ── Google OAuth ──────────────────────────────────
class GoogleAuthRequest(BaseModel):
    id_token: str

# ── Responses ─────────────────────────────────────
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    display_name: str
    phone_or_email: str
    user_role: Optional[str] = "analyst"

class UserResponse(BaseModel):
    id: str
    phone_or_email: str
    display_name: str
    auth_provider: str
    user_role: Optional[str] = "analyst"
