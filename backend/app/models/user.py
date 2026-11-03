import datetime
from sqlalchemy import String, DateTime, ForeignKey, Text, Float, JSON, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base

class User(Base):
    __tablename__ = "users"

    # Database column names renamed using mapped_column("<column_name>", ...)
    # Python attribute names remain unchanged so schemas, APIs, and frontend continue to work seamlessly.
    id: Mapped[str] = mapped_column("user_id", String(36), primary_key=True)
    phone_or_email: Mapped[str] = mapped_column("email", String(100), unique=True, index=True)
    display_name: Mapped[str] = mapped_column("full_name", String(100))
    auth_provider: Mapped[str] = mapped_column("login_method", String(20))  # 'email', 'google'
    hashed_password: Mapped[str] = mapped_column("password_hash", String(255), nullable=True)
    user_role: Mapped[str] = mapped_column("user_role", String(20), default="analyst")  # 'analyst', 'admin'
    is_verified: Mapped[bool] = mapped_column("is_email_verified", Boolean, default=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime, default=datetime.datetime.utcnow)

    scans: Mapped[list["Scan"]] = relationship("Scan", back_populates="user", cascade="all, delete-orphan")


class Scan(Base):
    __tablename__ = "scans"

    # Database column names renamed using mapped_column("<column_name>", ...)
    # Python attribute names remain unchanged so schemas, APIs, and frontend continue to work seamlessly.
    id: Mapped[str] = mapped_column("scan_id", String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column("user_id", String(36), ForeignKey("users.user_id"), index=True)
    channel: Mapped[str] = mapped_column("scan_channel", String(20), index=True)
    raw_input: Mapped[str] = mapped_column("input_text", Text)

    risk_score: Mapped[float] = mapped_column(Float)
    risk_tier: Mapped[str] = mapped_column(String(20), index=True)
    detected_category: Mapped[str] = mapped_column("scam_category", String(50), default="General Phishing")
    detected_language: Mapped[str] = mapped_column("message_language", String(30), default="English")

    header_analysis: Mapped[dict] = mapped_column("email_header_report", JSON, nullable=True)
    link_analysis: Mapped[list] = mapped_column("link_reports", JSON, nullable=True)
    shap_explanations: Mapped[list] = mapped_column("risk_factors", JSON, nullable=True)
    decoded_qr_url: Mapped[str] = mapped_column("qr_decoded_url", String(2048), nullable=True)

    created_at: Mapped[datetime.datetime] = mapped_column("scanned_at", DateTime, default=datetime.datetime.utcnow, index=True)

    user: Mapped["User"] = relationship("User", back_populates="scans")
