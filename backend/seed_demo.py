"""
Creates the demo logins and a few example scans on your own computer.

Run:  python seed_demo.py        (from the backend folder; safe to run again)

The passwords are printed in the README, so this refuses to run when ENVIRONMENT=production.
Only the two demo accounts and their example scans are touched.
"""
import asyncio
import sys
import uuid

from sqlalchemy import delete, select

from app.api.auth import hash_password
from app.core.config import settings
from app.core.database import AsyncSessionLocal, init_db
from app.models.user import Scan, User
from app.services.email_parser import email_parser
from app.services.ml_fusion import ml_fusion
from app.services.text_classifier import text_classifier
from app.services.url_engine import url_engine

ACCOUNTS = [
    ("admin@threatscan.test", "Admin@123", "Demo Admin", "admin"),
    ("user@threatscan.test", "User@1234", "Demo User", "analyst"),
]
EXAMPLES = [
    ("sms", "SBI: Your KYC is pending. Update now http://sbi-kyc-update.xyz/verify or your account will be blocked today"),
    ("sms", "482913 is your OTP for a payment of Rs 500. Valid for 10 minutes. Do not share it with anyone."),
    ("whatsapp", "Team lunch today at 1pm"),
    ("whatsapp", "Congratulations! You won Rs 25 lakh in KBC lottery. Send Rs 5000 processing fee to claim your prize."),
    ("email", "From: Boss <boss@company.example>\nReply-To: boss.office@mail.example\n"
              "Authentication-Results: mx.example; spf=fail\nSubject: Urgent\n\n"
              "I am in a meeting and cannot talk. Buy 5 gift cards today and send me the codes."),
    ("email", "From: GitHub <noreply@github.com>\nSubject: Your invoice\n\nView your invoice at https://github.com/settings/billing"),
]


async def seed() -> None:
    await init_db()
    async with AsyncSessionLocal() as db:
        for email, password, name, role in ACCOUNTS:
            user = (await db.execute(select(User).where(User.phone_or_email == email))).scalar_one_or_none()
            if user is None:
                user = User(id=f"usr_{uuid.uuid4().hex[:10]}", phone_or_email=email, auth_provider="email")
                db.add(user)
            user.display_name, user.user_role, user.is_verified = name, role, True
            user.hashed_password = hash_password(password)
            await db.flush()
            await db.execute(delete(Scan).where(Scan.user_id == user.id, Scan.id.like("scn_demo_%")))
            if role == "admin":
                continue
            for channel, text in EXAMPLES:
                links = [await url_engine.analyze_url(item) for item in url_engine.extract_urls(text)]
                headers = email_parser.parse_raw_email(text) if channel == "email" else None
                category, probability, language = text_classifier.classify_text_intent(text)
                result = ml_fusion.calculate_risk_fusion(channel, category, probability, headers or {}, links)
                db.add(Scan(id=f"scn_demo_{uuid.uuid4().hex[:8]}", user_id=user.id, channel=channel, raw_input=text,
                            risk_score=result["risk_score"], risk_tier=result["risk_tier"], detected_category=category,
                            detected_language=language, header_analysis=headers, link_analysis=links,
                            shap_explanations=result["shap_explanations"]))
        await db.commit()
    print("\nDemo logins are ready. Open http://localhost:5200\n")
    for email, password, name, _ in ACCOUNTS:
        print(f"  {name:<11} {email:<24} {password}")
    print()


if __name__ == "__main__":
    if settings.is_production:
        sys.exit("Refused: demo logins have public passwords and must not exist in production.")
    asyncio.run(seed())
