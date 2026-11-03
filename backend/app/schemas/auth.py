from pydantic import BaseModel, EmailStr, Field
from typing import Optional

# ── Register ──────────────────────────────────────
class RegisterRequest(BaseModel):
    display_name: str = Field(..., min_length=2, example="Yashu Patel")
    email: str = Field(..., example="yashu@example.com")
    password: str = Field(..., min_length=6, example="secure123")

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
    display_name: Optional[str] = Field(None, example="Yash Patel")
    password: Optional[str] = Field(None, example="secure123")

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
