# ThreatScan AI: Security Configuration

This file covers how authentication, sessions, the shared security store, CORS, rate limits and uploads are configured, and how to deploy to production.
Keep real secrets out of this file and out of the repository. Put them in `backend/.env` (git-ignored) or in your host's secret store.

---

## 1. Production checklist

The server checks items 1–7 at startup. If any fails, it refuses to start and names the setting, never its value.

1. Set `ENVIRONMENT=production`. `python serve.py` sets it for you.
2. Set `SECRET_KEY` to a random value of at least 32 characters. The default is refused.
   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
3. Keep the session cookie `Secure` (the production default) and `SameSite` set to `strict` or `lax`. Serve everything over **HTTPS**, because browsers drop `Secure` cookies on plain HTTP.
4. Set `CORS_ORIGINS` to empty (same-origin deployment, recommended) or to `https://` origins only, with no `localhost`.
5. Use a shared, persistent security store: `REDIS_URL`, or the database default (§4). The `memory` store is refused.
6. Configure Firebase (`FIREBASE_PROJECT_ID`). To run with email sign-in only, set `FIREBASE_REQUIRED=false` instead.
7. Configure SMTP (`SMTP_USER`, `SMTP_PASSWORD`). Without it no verification code can be delivered.
8. Leave the dev helpers unset: `ALLOW_DEMO_GOOGLE_AUTH`, `EXPOSE_DEV_OTP`, and `FORWARDED_ALLOW_IPS=*`. Startup refuses all three.
9. Serve the web app and the API from **one site** behind a reverse proxy (§6), and start the backend with `python serve.py` (§5).
10. Grant admin through the database `role` column, or with `ADMIN_EMAILS` for verified addresses you control.

If the store becomes unreachable while the server is running, production answers **503** on sign-in, logout and rate-limited routes. It never skips revocation or rate-limit checks.

## 2. Environment variables

The backend reads these from the environment or from `backend/.env`.

### Core

| Variable | Default | Purpose |
|---|---|---|
| `ENVIRONMENT` | `development` (`production` under `serve.py`) | `production` enables: <ul><li>the startup checks in §1</li><li>secure cookies and HSTS</li><li>no API docs</li><li>no dev sign-in helpers</li></ul> |
| `SECRET_KEY` | public default (dev only) | Signs session tokens and the stored email-code digests. **Required in production**, 32+ characters. Rotating it signs everyone out |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `720` (12 h) | Session lifetime. `/auth/me` renews a web session once half of it has passed. The renewed token keeps the same session id, so logging out revokes every renewal |
| `DATABASE_URL` | `backend/threatscan.db` (SQLite) | Database connection. SQLite runs in WAL mode. PostgreSQL works through an async driver URL |

### Security store (sessions, rate limits, email codes)

| Variable | Default | Purpose |
|---|---|---|
| `SECURITY_STORE` | empty: `redis` if `REDIS_URL` is set, otherwise `database` | One of: <ul><li>`redis`</li><li>`database`: the `security_state` table in `DATABASE_URL`</li><li>`memory`: one process only, tests only, refused in production</li></ul> |
| `REDIS_URL` | empty | Requires **Redis 7.0+**; startup refuses older versions. Use `rediss://` for TLS and include the password, e.g. `rediss://:PASSWORD@redis.internal:6380/0`. Keys are prefixed `threatscan:` |

### Production server (`backend/serve.py`)

| Variable | Default | Purpose |
|---|---|---|
| `HOST` | `127.0.0.1` | Bind address. Keep it on loopback or a private interface that only the proxy can reach |
| `PORT` | `8000` | |
| `WEB_CONCURRENCY` | `2` | Worker processes. Several workers are safe because security state is shared |
| `TRUSTED_PROXY_IPS` | `127.0.0.1` | Comma-separated proxy IPs or CIDRs whose `X-Forwarded-For` is trusted. `*` is refused |
| `LOG_LEVEL` | `info` | |

### Sessions and CORS

| Variable | Default | Purpose |
|---|---|---|
| `SESSION_COOKIE_NAME` | `threatscan_session` | Name of the HttpOnly session cookie |
| `COOKIE_SECURE` | empty (true in production) | Forces `Secure` on or off. Production refuses `false` |
| `COOKIE_SAMESITE` | `strict` | Cookie SameSite attribute |
| `CORS_ORIGINS` | empty | Comma-separated exact origins. Empty means the localhost dev origins in development and **none** in production. `*` is ignored |

### Rate limits

The format is `<count>/<seconds>`. Each window starts at the first request and counts atomically in the shared store, so the limit holds across workers and restarts.

| Variable | Default | Applies to |
|---|---|---|
| `RATE_LIMIT_LOGIN_PER_IP` | `30/300` | Password sign-in attempts per client IP |
| `RATE_LIMIT_LOGIN_FAILURES_PER_ACCOUNT` | `5/900` | Failed password sign-ins per account. After the limit, password sign-in for that account is locked until the window ends. Unknown emails are counted too, so the lockout reveals nothing about which accounts exist |
| `RATE_LIMIT_OTP_SEND_PER_EMAIL` | `3/600` | Email codes sent to one address |
| `RATE_LIMIT_OTP_SEND_PER_IP` | `10/600` | Email codes requested from one IP |
| `RATE_LIMIT_OTP_VERIFY_PER_IP` | `30/600` | Code checks per IP. A code is also deleted after 5 wrong attempts |
| `RATE_LIMIT_SCANS_PER_USER` | `60/60` | Scans per account |
| `RATE_LIMIT_ASSISTANT_PER_USER` | `20/60` | AI assistant messages per account |

Requests over a limit get HTTP 429 with a `Retry-After` header.

### Uploads and input

| Variable | Default | Purpose |
|---|---|---|
| `MAX_REQUEST_BYTES` | 12 MB | Any request body above this is refused with 413 before it is read |
| `MAX_QR_UPLOAD_BYTES` | 5 MB | QR image size limit |
| `MAX_QR_IMAGE_PIXELS` | 25,000,000 | Decompression-bomb guard: a width × height limit, checked from the image header before decoding |
| `MAX_SCAN_TEXT_CHARS` | 100,000 | Scan text limit (413 above it) |

The server checks a QR upload in this order:
1. Size.
2. File signature (PNG, JPEG, GIF, BMP and WEBP only).
3. A format in the image header that matches the signature.
4. Pixel count.

Only then is the image decoded, in a worker thread: first frame only, downscaled to 2000 px.

Assistant messages are limited to 4,000 characters. History is limited to the last 8 entries, with `user` and `assistant` roles only, so a client cannot inject a `system` message.

### Identity providers

| Variable | Purpose |
|---|---|
| `FIREBASE_PROJECT_ID` | Enables `/auth/firebase` (Google popup and phone SMS through Firebase). The backend verifies Firebase ID tokens against Google's public keys for this project. Email identities must be `email_verified` |
| `FIREBASE_CREDENTIALS_JSON` | Alternative to `FIREBASE_PROJECT_ID`: the path to a service-account JSON file, read only for its `project_id` |
| `FIREBASE_REQUIRED` | `true` by default: production refuses to start without Firebase. Set `false` to run with email sign-in only |
| `GOOGLE_CLIENT_ID` | Enables raw Google ID-token verification on `/auth/google` (audience check; `email_verified` required) |
| `ALLOW_DEMO_GOOGLE_AUTH` | `true` enables the shared demo Google account. **Development only**: production refuses to start with it |
| `ADMIN_EMAILS` | Comma-separated admin addresses. Takes effect only for accounts whose address is verified |
| `ADMIN_USERNAME`, `ADMIN_PASSWORD` | Optional HTTP Basic access to `/api/v1/admin/*`, for tooling. Disabled while `ADMIN_PASSWORD` is empty. Rate-limited per IP |

### Email

| Variable | Purpose |
|---|---|
| `SMTP_SERVER`, `SMTP_PORT` | Default `smtp.gmail.com:587` (STARTTLS) |
| `SMTP_USER`, `SMTP_PASSWORD` | Sender account. For Gmail, use an app password |
| `EXPOSE_DEV_OTP` | `true` returns the email code in the API response. It works only when SMTP is not configured and only in development; production refuses to start with it |

### Frontend (`frontend/.env`)

| Variable | Purpose |
|---|---|
| `VITE_FIREBASE_API_KEY`, `VITE_FIREBASE_AUTH_DOMAIN`, `VITE_FIREBASE_PROJECT_ID`, `VITE_FIREBASE_STORAGE_BUCKET`, `VITE_FIREBASE_MESSAGING_SENDER_ID`, `VITE_FIREBASE_APP_ID` | Firebase web config. These values are public by design. Google and phone sign-in appear only when these are set **and** the backend reports Firebase as enabled |

## 3. Authentication model

| Method | How identity is proven |
|---|---|
| Email + password | bcrypt hash, checked off the event loop. Unknown accounts take as long as wrong passwords |
| Email code | 6-digit code with a 5-minute lifetime, stored only as an HMAC digest. 5 attempts, counted atomically across workers, with a constant-time comparison. The code can be used once. Verifying it marks the address verified. A password set by someone who never verified the address is discarded |
| Google / phone | Firebase ID token verified on the backend: signature, project (`aud`/`iss`), expiry and `email_verified`. The client never supplies the email |
| Demo Google | Development opt-in only |

- **Password rule** (new passwords only): 8 characters to 72 bytes in UTF-8. 72 bytes is bcrypt's limit, and longer input is refused with 422. Existing shorter passwords still sign in.
- No account is ever created implicitly from a token. A token for a deleted user is rejected.
- Roles come only from the backend: `/auth/me` returns `user_role`. The frontend never decides who is an admin.
- `/auth/register` (password without email verification) is disabled in production. Sign-up goes through the email code.

## 4. Sessions, revocation and the shared store

**Web app.** Sign-in sets an `HttpOnly`, `SameSite=Strict` cookie, which is `Secure` in production. The web app never receives the token, and nothing is stored in `localStorage` or `sessionStorage`.

**CSRF.** Cookie-authenticated `POST`, `PUT`, `PATCH` and `DELETE` requests must carry `X-Requested-With: ThreatScan`.
- A cross-site form cannot set that header.
- A cross-site `fetch` with it needs a CORS preflight, which the allowlist refuses.
- `SameSite=Strict` is a second layer.

**Chrome extension.** The user signs in from the popup with their own ThreatScan account, and the bearer token lives in `chrome.storage.local`, which only the extension can read.
- Requests come only from the background service worker. It ignores messages from other extensions and any token or URL a page supplies.
- There is no fallback or shared account.
- The token is revoked on the server on sign-out and when the server URL is changed. A revoked or expired token is dropped.
- Without network access the Gmail banner says **OFFLINE ESTIMATE**, never "verified".

**Tokens.** Each session token carries `sub`, `iat`, `exp` and a session id `sid`. Renewal keeps the `sid`; for tokens issued before session ids existed, the old `jti` serves as the session id.

Logout revokes the session in the shared store:
- It covers every token of the session, including one renewed by a concurrent request.
- It works across workers and survives restarts.
- When a request carries both a bearer token and the session cookie, both are revoked.

The revocation record lasts the configured lifetime + 60 s, which provably covers every token of the session:
1. Tokens whose `exp − iat` exceeds the configured lifetime (+60 s slack) are rejected. Shortening `ACCESS_TOKEN_EXPIRE_MINUTES` therefore signs out longer-lived sessions instead of letting them outlive their revocation.
2. Renewal needs a valid, unrevoked token.
3. `/auth/me` re-checks revocation after minting a renewal, so a logout that lands mid-renewal on any worker never gets a live cookie back.

Keep host clocks NTP-synced: the 60 s slack covers small skew between workers and hosts.

Tampered tokens, `alg=none` tokens, tokens missing claims and expired tokens are all rejected. Tokens never travel in URLs.

**What the store holds** (all with expiry):

| Key | Contents | Lifetime |
|---|---|---|
| `revoked:<sid>` | Logged-out session | Token lifetime + 60 s |
| `rl:<rule>:<ip/account>` | Rate-limit counters | The rule's window |
| `otp:<email>` | Code digest, pending name, pending password hash | 5 min |
| `otp-attempts:<email>` | Wrong-code counter | 5 min |

**Failure policy.**

| | Store unreachable at startup | Store fails while running |
|---|---|---|
| Production | Refuses to start | HTTP 503 on the affected routes (fail closed) |
| Development | Prints a note and uses process memory | Logs the error type and switches to memory until restart |

Logs record only the exception type, never connection URLs or passwords.

**Database store.** This is the default with no Redis. The `security_state` table lives in the same database and is created at startup.
- Expired rows are swept as part of normal writes.
- It needs SQLite 3.35+ (for `RETURNING`) or PostgreSQL.
- SQLite runs in WAL mode with a 15 s busy timeout. That suits a single host. Use Redis for several hosts or heavy traffic.

## 5. Production startup

From `backend/`, with the environment configured:

```powershell
python serve.py
```

`serve.py` sets `ENVIRONMENT=production` when it is unset. It binds to `127.0.0.1:8000` with `WEB_CONCURRENCY` workers, trusts `X-Forwarded-For` only from `TRUSTED_PROXY_IPS`, and turns off the `Server` header.

The equivalent plain uvicorn command:

```powershell
$env:ENVIRONMENT='production'; uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 2 --proxy-headers --forwarded-allow-ips=127.0.0.1 --no-server-header
```

**Proxy headers.**
- Uvicorn ignores `X-Forwarded-For` from any peer that is not trusted.
- From a trusted proxy, it takes the rightmost address that is not itself a trusted proxy. Values a client puts at the front of the header cannot choose the client IP.

This matters because the IP keys the rate limits. Without proxy headers, every user appears as the proxy and shares one limit. With `*`, any client can pick its own IP.

## 6. HTTPS and reverse proxy

Serve the built frontend and `/api` from one HTTPS origin. Here is an nginx example; adjust the paths and domain:

```nginx
server {
    listen 80;
    server_name threatscan.example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl http2;
    server_name threatscan.example.com;
    ssl_certificate     /etc/letsencrypt/live/threatscan.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/threatscan.example.com/privkey.pem;

    client_max_body_size 12m;                # matches MAX_REQUEST_BYTES

    root /srv/threatscan/frontend/dist;      # output of: npm run build
    location / {
        try_files $uri /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host              $host;
        proxy_set_header X-Forwarded-For   $remote_addr;   # overwrite: nginx is the edge
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;                           # AI assistant replies can be slow
    }
}
```

- If a CDN or load balancer sits in front of nginx:
  - use `$proxy_add_x_forwarded_for`;
  - add the CDN's ranges with nginx `set_real_ip_from`, or add them to `TRUSTED_PROXY_IPS`.
- Leave `CORS_ORIGINS` empty for this same-origin setup.
- Optional: add a `Content-Security-Policy` header for the static frontend at the proxy.
- The Chrome extension needs the production origin in `manifest.json` `host_permissions`. Set its server URL in the popup to `https://threatscan.example.com`.

## 7. Firebase (Google and phone sign-in)

1. Create a Firebase project. Under **Authentication → Sign-in method**, enable **Google** and/or **Phone**.
2. Under **Authentication → Settings → Authorized domains**, add your production domain.
3. Copy the web app config into `frontend/.env` as `VITE_FIREBASE_*` and rebuild the frontend.
4. Set `FIREBASE_PROJECT_ID` on the backend. No service-account secret is needed.
   - The backend checks tokens against Google's public certificates, so it needs outbound HTTPS to `www.googleapis.com`.
   - The `google-auth` package is in `requirements.txt`.
5. Check `/api/v1/auth/providers`: it should report `firebase: true`.

The phone provider needs Firebase billing for SMS. Test it with Firebase's test phone numbers before going live.

## 8. Backup and recovery

- **Database.** Back up user accounts and scan history; this is the data that matters.
  - SQLite, while running (WAL-safe): `sqlite3 threatscan.db ".backup 'backup-2026-12-03.db'"` or `VACUUM INTO 'backup.db'`. Never copy the `.db` file alone while it has a `-wal` file.
  - PostgreSQL: `pg_dump`.
- **Security store.** The data is short-lived and need not be backed up.
  - Losing it clears rate-limit counters and pending email codes.
  - It also clears revocations, so logged-out tokens become valid again until they expire (at most `ACCESS_TOKEN_EXPIRE_MINUTES`).
  - With Redis, turn on AOF or RDB persistence to avoid that.
  - After a suspected compromise, rotate `SECRET_KEY` to invalidate every session at once.
- **Restore.** Stop the backend, put the database file back (or `psql < dump.sql`), then start it. The tables are created if missing.

## 9. Development setup

Development needs no configuration. `backend/.env.example` lists every setting, with the production ones commented out.

```powershell
cd backend; python -m uvicorn app.main:app --host 127.0.0.1 --port 8500 --reload
```

```powershell
cd frontend; npm run dev
```

- The security store defaults to the database, so dev logins and lockouts also survive restarts.
- Without SMTP, email codes are printed to the backend console. Set `EXPOSE_DEV_OTP=true` to also get them in the API response.
- `ALLOW_DEMO_GOOGLE_AUTH=true` enables the shared demo Google account.

## 10. Verifying

Run these from `backend/`. Each suite uses its own temporary database, never touches `threatscan.db`, and never sends email.

| Command | Covers |
|---|---|
| `python test_security.py` | <ul><li>Auth, ownership (IDOR), CSRF, admin, OTP abuse</li><li>Concurrent guessing</li><li>Session revocation, including renewal races and pre-upgrade tokens</li><li>Token tampering, password rules, assistant input</li></ul> Pass test-name fragments as arguments to run a subset |
| `python test_state_store.py` | The store contract (memory, database, Redis with `TEST_REDIS_URL`), the failure policy and the Redis version gate |
| `python test_multiprocess.py` | <ul><li>Separate OS processes hammering the database store: exact counters, single-use pop, persistence</li><li>Real servers: revocation and lockout shared across processes and surviving restarts</li><li>Concurrent bursts on two servers and on `--workers 2`</li><li>Proxy-header spoofing</li></ul> On Windows, run it in its own console: uvicorn's multi-worker shutdown can send Ctrl-C to the console that started it |
| `python test_production_config.py` | Every unsafe production setting is refused without printing secrets; a valid production server runs hardened |
| `python test_firebase_auth.py` | Firebase verification with locally signed RS256 tokens: wrong project, expired, unverified email, forged signature |
| `python test_admin_api.py`, `python test_input_parsing.py`, `python test_ml_inference.py` | Admin API, parser linearity, ML pipeline |

To run the Redis contract, point it at a disposable Redis. The suite writes keys:

```powershell
$env:TEST_REDIS_URL='redis://127.0.0.1:6379/15'; python test_state_store.py
```

**Extension.** The tests under `extension/test/` are not loaded by `manifest.json`.
- `node test/background.test.mjs` runs the real service worker against a scratch backend. Set `BACKEND_URL`, `USER_A`, `USER_B` and `PASSWORD` for two test accounts.
- `test/content-harness.html` and `test/popup-harness.html` load the real content script and popup. Serve `extension/` over HTTP, then call `runHarness()` or `runPopupHarness(email, password)` in the console.

`test_scan.py`, `test_auth.py` and `test_admin.py` target a running server, and `test_admin.py` writes to `threatscan.db` directly. Run them only against a scratch server and database.

## 11. Reporting a vulnerability

Report suspected vulnerabilities privately to the maintainers rather than in a public issue.
