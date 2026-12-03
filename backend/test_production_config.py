"""Production-mode checks: unsafe configuration refuses to start, and a valid one runs hardened.

    python test_production_config.py

Uses temporary SQLite files and ports 8621-8623. No email is sent: the test account is created by a
development server with SMTP disabled, and production SMTP settings are dummies that are never used.
"""
import os
import secrets
import subprocess
import sys
import tempfile
import time

import httpx

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = tempfile.mkdtemp(prefix="threatscan-prod-")
DB = "sqlite+aiosqlite:///" + os.path.join(TMP, "prod.db").replace("\\", "/")
SECRET = secrets.token_hex(32)
PASSWORD = "Prod-check-pass-1"

GOOD = {
    "ENVIRONMENT": "production", "SECRET_KEY": SECRET, "DATABASE_URL": DB,
    "CORS_ORIGINS": "https://threatscan.example.com", "SMTP_USER": "dummy@example.com", "SMTP_PASSWORD": "dummy-not-used",
    "FIREBASE_PROJECT_ID": "threatscan-prod-check", "SECURITY_STORE": "database", "REDIS_URL": "",
    "COOKIE_SECURE": "", "COOKIE_SAMESITE": "strict", "ALLOW_DEMO_GOOGLE_AUTH": "", "EXPOSE_DEV_OTP": "",
    "FIREBASE_CREDENTIALS_JSON": "", "FORWARDED_ALLOW_IPS": "127.0.0.1",  # set explicitly, so backend/.env can't fill them
    "PYTHONDONTWRITEBYTECODE": "1",
}


def env(**overrides) -> dict:
    e = {k: v for k, v in os.environ.items() if k not in ("FORWARDED_ALLOW_IPS", "FIREBASE_CREDENTIALS_JSON", "ADMIN_EMAILS")}
    e.update(GOOD)
    e.update(overrides)
    return e


# What the server uses when SECRET_KEY is unset (public, in app/core/config.py). Tests pass "unset" values
# explicitly: removing a variable would let backend/.env fill it in.
PUBLIC_DEFAULT_SECRET = "threatscan-ai-super-secret-key-change-in-production-2026"


def config_error(**overrides) -> str:
    r = subprocess.run([sys.executable, "-c", "import app.core.config"], cwd=HERE, env=env(**overrides), capture_output=True, text=True)
    return r.stderr if r.returncode else ""


def serve(port: int, e: dict) -> subprocess.Popen:
    flags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    return subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
                            cwd=HERE, env=e, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, creationflags=flags)


def wait_up(p: subprocess.Popen, port: int) -> bool:
    for _ in range(180):
        try:
            if httpx.get(f"http://127.0.0.1:{port}/", timeout=1).status_code == 200:
                return True
        except httpx.HTTPError:
            pass
        if p.poll() is not None:
            return False
        time.sleep(0.5)
    return False


def stop(p: subprocess.Popen):
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
    else:
        p.terminate()
    p.wait(timeout=20)


def check(label: str, ok: bool, detail="") -> bool:
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + (f"  ({detail})" if detail and not ok else ""), flush=True)
    return ok


def main() -> int:
    results = [check("valid production configuration loads", config_error() == "", config_error())]
    bad = {
        "default/short SECRET_KEY": ({"SECRET_KEY": "short-secret-value-xyz"}, "SECRET_KEY"),
        "SECRET_KEY unset (public default)": ({"SECRET_KEY": PUBLIC_DEFAULT_SECRET}, "SECRET_KEY"),
        "SECRET_KEY empty": ({"SECRET_KEY": ""}, "SECRET_KEY"),
        "http CORS origin": ({"CORS_ORIGINS": "http://threatscan.example.com"}, "CORS_ORIGINS"),
        "localhost CORS origin": ({"CORS_ORIGINS": "https://localhost:5200"}, "CORS_ORIGINS"),
        "insecure cookies": ({"COOKIE_SECURE": "false"}, "COOKIE_SECURE"),
        "SameSite=None": ({"COOKIE_SAMESITE": "none"}, "COOKIE_SAMESITE"),
        "memory store": ({"SECURITY_STORE": "memory"}, "SECURITY_STORE"),
        "redis without URL": ({"SECURITY_STORE": "redis"}, "REDIS_URL"),
        "demo Google enabled": ({"ALLOW_DEMO_GOOGLE_AUTH": "true"}, "ALLOW_DEMO_GOOGLE_AUTH"),
        "dev OTP exposure": ({"EXPOSE_DEV_OTP": "true"}, "EXPOSE_DEV_OTP"),
        "trust-all proxy headers": ({"FORWARDED_ALLOW_IPS": "*"}, "FORWARDED_ALLOW_IPS"),
        "no Firebase": ({"FIREBASE_PROJECT_ID": ""}, "Firebase"),
        "no SMTP": ({"SMTP_USER": "", "SMTP_PASSWORD": ""}, "SMTP"),
    }
    for label, (overrides, expected) in bad.items():
        err = config_error(**overrides)
        results.append(check(f"refuses to start: {label}", expected in err and "Unsafe production configuration" in err, err[-300:]))
    err = config_error(SECRET_KEY="short-secret-value-xyz", SMTP_PASSWORD="dummy-not-used")
    results.append(check("startup errors never print secret values", "short-secret-value-xyz" not in err and "dummy-not-used" not in err))
    results.append(check("email-only deployments can opt out of Firebase", config_error(FIREBASE_PROJECT_ID="", FIREBASE_REQUIRED="false") == ""))

    # Unreachable Redis: the server must refuse to start rather than run without revocation checks
    p = serve(8621, env(SECURITY_STORE="redis", REDIS_URL="redis://:hunter2-secret@127.0.0.1:6399/0"))
    up = wait_up(p, 8621)
    out = "" if up else (p.stdout.read() if p.stdout else "")
    if up:
        stop(p)
    results.append(check("production refuses to start when Redis is unreachable", not up, "server came up"))
    results.append(check("Redis password never printed", "hunter2-secret" not in out))

    # A real server start (not only the config import) with mandatory settings missing exits without serving
    p = serve(8624, env(SECRET_KEY=PUBLIC_DEFAULT_SECRET, SMTP_PASSWORD="dummy-not-used", FIREBASE_PROJECT_ID=""))
    up = wait_up(p, 8624)
    out = "" if up else (p.stdout.read() if p.stdout else "")
    if up:
        stop(p)
    results.append(check("server with SECRET_KEY and Firebase missing exits before serving, naming both",
                         not up and p.returncode not in (None, 0) and "SECRET_KEY" in out and "Firebase" in out, out[-300:]))
    results.append(check("...and prints no secret values", "dummy-not-used" not in out))

    # Create a test account with a development server (SMTP off, dev OTP), then serve it in production
    dev = serve(8622, env(ENVIRONMENT="development", SMTP_USER=" ", SMTP_PASSWORD=" ", EXPOSE_DEV_OTP="true"))
    assert wait_up(dev, 8622), "dev server failed"
    try:
        r = httpx.post("http://127.0.0.1:8622/api/v1/auth/send-otp", json={"email": "prod@prod.test", "password": PASSWORD})
        httpx.post("http://127.0.0.1:8622/api/v1/auth/verify-otp", json={"email": "prod@prod.test", "otp": r.json()["demo_otp"]}).raise_for_status()
    finally:
        stop(dev)

    p = serve(8623, env())
    assert wait_up(p, 8623), "production server failed to start"
    base = "http://127.0.0.1:8623"
    try:
        results.append(check("production: API docs disabled",
                             httpx.get(f"{base}/docs").status_code == 404 and httpx.get(f"{base}/api/v1/openapi.json").status_code == 404))
        r = httpx.get(f"{base}/")
        results.append(check("production: HSTS header", "max-age=" in r.headers.get("strict-transport-security", "")))
        r = httpx.post(f"{base}/api/v1/auth/login", json={"email": "prod@prod.test", "password": PASSWORD}, headers={"X-Requested-With": "ThreatScan"})
        cookie = r.headers.get("set-cookie", "")
        results.append(check("production: session cookie is Secure, HttpOnly, SameSite=Strict",
                             r.status_code == 200 and "Secure" in cookie and "HttpOnly" in cookie and "samesite=strict" in cookie.lower(), cookie))
        results.append(check("production: demo Google refused",
                             httpx.post(f"{base}/api/v1/auth/google", json={"id_token": "mock-google-token"}).status_code == 403))
        r = httpx.post(f"{base}/api/v1/auth/register", json={"display_name": "Tester", "email": "x@prod.test", "password": PASSWORD})
        results.append(check("production: unverified /register refused with 403", r.status_code == 403, f"{r.status_code} {r.text}"))
        r = httpx.post(f"{base}/api/v1/auth/login", json={"email": "x@prod.test", "password": PASSWORD}, headers={"X-Requested-With": "ThreatScan"})
        results.append(check("...and created no account (that password does not sign in)", r.status_code == 401, r.status_code))
        prov = httpx.get(f"{base}/api/v1/auth/providers").json()
        results.append(check("production: providers report Firebase on, demo off", prov["firebase"] is True and prov["demo_google"] is False, prov))
        r = httpx.post(f"{base}/api/v1/auth/firebase", json={"id_token": "forged.token.value"})
        results.append(check("production: forged Firebase token rejected", r.status_code == 401, r.text))
    finally:
        stop(p)

    print(f"\n{sum(results)}/{len(results)} production checks passed")
    return 0 if all(results) else 1


def test_production_config():
    assert main() == 0


if __name__ == "__main__":
    sys.exit(main())
