"""/auth/firebase against real RS256-signed ID tokens.

    python test_firebase_auth.py

No Firebase project is contacted: the test signs tokens with its own RSA key and serves that key's
certificate in place of Google's public certificate list. Everything else is the production path:
google-auth's signature, audience and expiry checks, then the endpoint's identity rules.
This proves the server-side verification logic, not a live Firebase project configuration.
"""
import asyncio
import datetime
import os
import sys
import tempfile
import time
import uuid

_tmp = tempfile.mkdtemp(prefix="threatscan-fb-")
PROJECT = "threatscan-fb-test"
os.environ.update({
    "DATABASE_URL": "sqlite+aiosqlite:///" + os.path.join(_tmp, "fb.db").replace("\\", "/"),
    "ENVIRONMENT": "development", "FIREBASE_PROJECT_ID": PROJECT, "SMTP_USER": " ", "SMTP_PASSWORD": " ",
})
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import jwt  # noqa: E402
from cryptography import x509  # noqa: E402
from cryptography.hazmat.primitives import hashes, serialization  # noqa: E402
from cryptography.hazmat.primitives.asymmetric import rsa  # noqa: E402
from cryptography.x509.oid import NameOID  # noqa: E402
from google.oauth2 import id_token as google_id_token  # noqa: E402
from httpx import ASGITransport, AsyncClient  # noqa: E402

from app.main import app  # noqa: E402
from app.core.database import init_db  # noqa: E402


def keypair():
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "test-securetoken")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - datetime.timedelta(days=1))
            .not_valid_after(now + datetime.timedelta(days=1)).sign(key, hashes.SHA256()))
    pem_key = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    return pem_key, cert.public_bytes(serialization.Encoding.PEM).decode()


GOOD_KEY, GOOD_CERT = keypair()
ROGUE_KEY, _ = keypair()
google_id_token._fetch_certs = lambda request, url: {"kid-1": GOOD_CERT}  # stands in for Google's cert endpoint


def token(key=GOOD_KEY, aud=PROJECT, exp_in=3600, **claims) -> str:
    now = int(time.time())
    body = {"iss": f"https://securetoken.google.com/{aud}", "aud": aud, "sub": uuid.uuid4().hex,
            "iat": now - 10, "exp": now + exp_in, "auth_time": now - 10, **claims}
    return jwt.encode(body, key, algorithm="RS256", headers={"kid": "kid-1"})


async def main() -> int:
    await init_db()
    failures = 0
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        async def post(tok: str, **extra):
            c.cookies.clear()
            return await c.post("/api/v1/auth/firebase", json={"id_token": tok, **extra})

        email = f"google-{uuid.uuid4().hex[:6]}@fb.test"
        cases = []
        r = await post(token(email=email, email_verified=True, name="Real Google User"),
                       phone_or_email="boss@fb.test", display_name="Spoofed")
        cases.append(("verified Google email signs in as the token's email (client-sent identity ignored)",
                      r.status_code == 200 and r.json()["phone_or_email"] == email and r.json()["display_name"] == "Real Google User", r.text))
        me = await c.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {r.json().get('access_token', '')}"})
        cases.append(("the issued session works", me.status_code == 200 and me.json()["phone_or_email"] == email, me.text))
        r2 = await post(token(email=email, email_verified=True))
        cases.append(("same Google identity maps to the same account", r2.json().get("user_id") == r.json().get("user_id"), r2.text))
        r = await post(token(phone_number="+15555550123"))
        cases.append(("phone sign-in uses the token's phone number", r.status_code == 200 and r.json()["phone_or_email"] == "+15555550123", r.text))
        r = await post(token(email=f"u-{uuid.uuid4().hex[:4]}@fb.test", email_verified=False))
        cases.append(("unverified email refused", r.status_code == 401, r.text))
        r = await post(token(key=ROGUE_KEY, email="attacker@fb.test", email_verified=True))
        cases.append(("token signed by another key refused", r.status_code == 401, r.text))
        r = await post(token(aud="some-other-project", email="x@fb.test", email_verified=True))
        cases.append(("token for another Firebase project refused", r.status_code == 401, r.text))
        r = await post(token(exp_in=-600, email="old@fb.test", email_verified=True))
        cases.append(("expired token refused", r.status_code == 401, r.text))
        r = await post(token())
        cases.append(("token without email or phone refused", r.status_code == 401, r.text))
        r = await post(jwt.encode({"aud": PROJECT, "email": "x@fb.test", "email_verified": True}, None, algorithm="none"))
        cases.append(("unsigned token refused", r.status_code == 401, r.text))

        for label, ok, detail in cases:
            print(f"{'PASS' if ok else 'FAIL'}  {label}" + ("" if ok else f"  ({detail[:200]})"))
            failures += not ok
    print(f"\n{len(cases) - failures}/{len(cases)} Firebase verification checks passed")
    return failures


def test_firebase_auth():
    assert asyncio.run(main()) == 0


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(main()) else 0)
