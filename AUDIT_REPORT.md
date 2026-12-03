# ThreatScan AI: Project Audit Report

| Round | Date | Scope |
|---|---|---|
| 1 | 2026-12-03 | Audit of frontend, API integration and auth layer (Appendix A) |
| 2 | 2026-12-03 | Security hardening, the open items from round 1, product improvements, second review |
| 3 | 2026-12-03 | Production hardening: shared persistent security state, production server and config validation, auth and extension verification, independent audit (§R3) |

All testing used isolated scratch databases (temp SQLite files) and test accounts on `*.verify.test` and `*.security-check.test`, with SMTP disabled.
The real `backend/threatscan.db` was never opened, and no real email was sent.
Configuration and deployment guidance is in [SECURITY.md](SECURITY.md).

---

## R3. Round 3: final production hardening

### R3.1 Round-2 remaining risks: re-checked

| Round-2 risk | Status |
|---|---|
| In-memory revocation, rate limits and OTP store (lost on restart, not shared by workers) | **Fixed** (R3-1). Covered by `test_multiprocess.py` on real servers |
| Client IP behind a reverse proxy | **Fixed**: `serve.py` trusts proxy headers only from `TRUSTED_PROXY_IPS`, and production refuses `FORWARDED_ALLOW_IPS=*`. Spoofing was tested on a real server |
| Default `SECRET_KEY` in your `.env` | **Still needs your action**. Production now refuses to start unless the key is non-default and at least 32 characters |
| Account lockout can be triggered by others | Unchanged (accepted). Email-code sign-in still works for a locked account |
| Scan ML work on the event loop | Unchanged (Low). bcrypt, a similar CPU cost, now runs in a thread pool |
| Every round-1 and round-2 fix | Kept. `test_security.py` grew from 15 to 28 checks, and all pass |

### R3.2 Findings

Confirmed issues were shown by a test or by direct evidence. Potential issues were found by code review.

| # | Finding | Type | Impact before the fix | Severity | Fix |
|---|---|---|---|---|---|
| R3-1 | Revocation list, rate-limit counters, email codes and attempt counters were kept in process memory | Confirmed (documented in round 2) | <ul><li>A restart made logged-out tokens valid again (up to 12 h) and reset every limit.</li><li>With several workers, each had its own limits, so brute-force limits multiplied, and a logout on one worker was not seen by the others</li></ul> | High | New shared store `core/state_store.py`, backed by Redis or a database table. Atomic counters and expiry everywhere. Production fails closed (503 at runtime, refuses to start); development falls back to memory |
| R3-2 | Logging out did not revoke a session's renewed tokens. `/auth/me` issued a renewed token with a new `jti`, and logout revoked only the token it was handed | Confirmed (test) | A token renewed by a concurrent request, or held by another tab, stayed valid after logout | Medium | Tokens carry a session id (`sid`) that is kept across renewals. Logout revokes the `sid` for the token lifetime + 60 s (`test_logout_revokes_concurrently_renewed_session`) |
| R3-3 | Passwords over 72 bytes caused a 500 (bcrypt 5 raises), and `send-otp` had no minimum length | Confirmed (test) | Server errors on long passwords; weak passwords allowed at sign-up | Medium | New passwords must be 8 characters to 72 bytes, enforced by schema validation (422) and in the sign-up form |
| R3-4 | Assistant API accepted `role: "system"` history entries, unbounded messages and history, and had no per-user limit | Confirmed (test) | <ul><li>Client-written system instructions to the model</li><li>LLM cost and CPU DoS</li></ul> | Medium | Roles limited to `user`/`assistant`; 4,000 characters; last 8 entries; `RATE_LIMIT_ASSISTANT_PER_USER` |
| R3-5 | Gmail extension: when the server was unreachable, the quick local heuristic result was shown as **"EMAIL VERIFIED"** | Confirmed (harness) | False assurance on a phishing email whenever the backend was down | Medium | Labelled **OFFLINE ESTIMATE**, with "not a full verdict" text |
| R3-6 | Extension popup: saving a different server URL dropped the token locally but left it valid on the old server | Confirmed (popup harness against the old code: the token still returned 200) | A token stayed usable until expiry | Low | The token is revoked on the old server first |
| R3-7 | Production startup checked only `SECRET_KEY`. Localhost or `http://` CORS, non-Secure cookies, a memory store, dev auth flags (`ALLOW_DEMO_GOOGLE_AUTH`, `EXPOSE_DEV_OTP`), `FORWARDED_ALLOW_IPS=*`, and missing Firebase or SMTP all started silently | Confirmed | An unsafe production configuration would start without any warning | Medium | `production_problems()` refuses to start and names each setting, never a value (`test_production_config.py`) |
| R3-8 | `google-auth` (Firebase verification) and `redis` were imported but missing from `requirements.txt` | Confirmed | A fresh install had broken Google and phone sign-in, and could not use Redis | Medium | Added |
| R3-9 | Email codes were kept in plaintext | Confirmed (hardening) | Now that codes persist in Redis or the database, anyone with read access to the store could read live codes | Low | Stored as HMAC-SHA256 with `SECRET_KEY`; single use enforced by an atomic get-and-delete |
| R3-10 | bcrypt ran on the event loop | Confirmed (code) | Each sign-in stalled every request for about 0.2–0.3 s; login floods degraded the whole service | Low | `run_in_threadpool` |
| R3-11 | Admin HTTP Basic: `compare_digest` on `str` raises `TypeError` for non-ASCII input | Confirmed by code and Python's documented behaviour; not executed | A 500 instead of a 401 | Low | Compares UTF-8 bytes |
| R3-12 | Redis older than 7.0 lacks `EXPIRE NX` | Confirmed (code) | Every rate-limited request would have failed with 503 | Low | The startup check refuses Redis < 7.0 with a readable reason (`test_state_store.py`) |
| R3-13 | Attempt counting was check-then-increment, so concurrent wrong passwords or codes could each pass the check before any counted | Potential, now fixed | Not exploitable in one process (no `await` in between), but real with several workers and a shared store | Medium | Atomic increment **before** the check. Tested with concurrent guesses, both in-process and against `--workers 2` (lockout at exactly 5) |
| R3-14 | The same email code could be redeemed twice by concurrent requests | Potential, now fixed | Double account-creation race | Low | Atomic get-and-delete of the code (`test_otp_single_use_under_race`) |
| R3-15 | Renewing a token issued before session ids existed gave the new token a fresh session id, so logging out with the old token left the renewed one valid | Confirmed (new test failed before the fix) | A token stayed usable after logout, for sessions that predate this upgrade | Medium | Renewal keeps the old token's `jti` as the session id (`test_logout_revokes_renewed_pre_upgrade_session`) |
| R3-16 | A token could be valid for longer than the revocation record. The record lasts one configured lifetime, but tokens issued before `ACCESS_TOKEN_EXPIRE_MINUTES` was lowered, or crafted with a longer `exp`, were accepted | Confirmed (test) | After the lifetime is shortened, a logged-out token could outlive its revocation | Low | Tokens whose `exp − iat` exceeds the configured lifetime + 60 s are rejected (`test_revocation_record_outlives_every_session_token`) |
| R3-17 | `/auth/me` handed out a renewed cookie even when a logout landed, on any worker, while it was minting. Safety relied on the 60 s margin alone | Confirmed (test simulates another worker's logout mid-renewal) | A renewal minted more than 60 s after a concurrent logout could outlive the revocation | Low | Revocation is re-checked after minting; a revoked session gets no cookie (`test_renewal_minted_after_logout_is_not_handed_out`) |
| R3-18 | Logout revoked only the bearer token when a request carried both a bearer token and the session cookie | Confirmed (test) | The cookie session stayed signed in | Low | Every presented token is revoked (`test_logout_revokes_both_presented_tokens`) |

**Session revocation guarantee (after R3-15 to R3-18).** Logout revokes the session id shared by every token of the session. The record lasts the configured lifetime + 60 s. It covers every token of the session for three reasons:
- an accepted token never lives longer than one lifetime past its `iat`;
- a renewal needs an unrevoked token;
- `/auth/me` re-checks revocation after minting, so it never hands out a renewal minted after the logout.

This holds across workers and restarts because the record is in the shared store.

**Audited with no new issue found** (tests or harness, not only reading):
- **IDOR:** scan GET, DELETE and export, history, stats, and the extension worker for user A vs user B.
- **Admin authorization:** non-admins get 403; an unverified listed email gets no admin.
- **CSRF:** a cookie POST without the header gets 403; a `text/plain` login gets 422 and no cookie.
- **XSS:** hostile sender, subject and server fields in the Gmail banner and tooltip render as text.
- **Token tampering:** tampered, `alg=none` and expired tokens are rejected.
- **Browser storage:** no token in `localStorage`, `sessionStorage` or JS-visible cookies.
- **Uploads:** QR limits.
- **CORS allowlist.**
- **Information disclosure:** no docs in production, generic auth errors, logs record exception types only, startup errors never print secrets.

### R3.3 Test results (final run, 2026-12-03, after every code change)

| Suite | Result |
|---|---|
| `backend/test_security.py` (temp DB, database store) | **PASS 28/28**. Includes the 5 session-revocation tests: pre-upgrade renewal, record length, renewal minted after logout, bearer + cookie logout, concurrent renewal |
| `backend/test_state_store.py` | **PASS**: memory and database contracts, dev fallback, production fail-closed, Redis version gate. Redis contract **SKIPPED** (no Redis server here) |
| `backend/test_multiprocess.py` (real uvicorn servers and separate OS processes) | **PASS 16/16**: <ul><li>database store: 400 concurrent increments from 4 processes are exact (1..400, no repeats); one email code popped by 6 processes is redeemed exactly once; the counter is intact after every writer exits</li><li>30 concurrent wrong passwords split across 2 servers: exactly 5 checked, 25 refused</li><li>the same burst against `--workers 2`: exactly 5</li><li>token and logout shared between processes</li><li>revocation, lockout and pending code survive a restart</li><li>spoofed `X-Forwarded-For` ignored from an untrusted peer and from client-prepended values</li><li>separate clients keep separate limits</li></ul> The first attempt in a combined run was aborted by a Windows console Ctrl-C during uvicorn's multi-worker shutdown (a runner artifact; no check failed). It was re-run in its own process group: 16/16 |
| `backend/test_production_config.py` | **PASS 29/29**: <ul><li>refuses to start for each of 14 unsafe or missing settings, including `SECRET_KEY` unset (public default) and empty</li><li>a real server start with `SECRET_KEY` and Firebase missing exits before serving, names both and prints no secret</li><li>unreachable Redis refused without printing its password</li><li>production `/register` returns 403 and creates no account</li><li>no docs, HSTS, Secure/HttpOnly/Strict cookie, demo Google 403, forged Firebase token 401</li></ul> |
| `backend/test_firebase_auth.py` (RS256 tokens signed with a local test key; Google's cert fetch stubbed) | **PASS 10/10** |
| `test_admin_api.py`, `test_input_parsing.py`, `test_ml_inference.py` | **PASS** |
| Frontend `tsc -b`, `oxlint`, `vite build` | **PASS** (one existing lint warning) |
| Extension `node --check` (all JS files) | **PASS** |
| `extension/test/background.test.mjs`: real worker against a scratch backend | **PASS 8/8** |
| Content-script harness (Gmail-shaped DOM, Gmail-like CSP, hostile payloads) | **PASS 11/11** |
| Popup harness (real `popup.html`/`popup.js` against a scratch backend) | **PASS 10/10** |
| Web app in the built-in browser (scratch backend and Vite) | **PASS**: <ul><li>short password rejected in the sign-up form</li><li>Google button disabled with an explanation when there is no Firebase</li><li>sign-in shows only the account's own data; no token visible to JS</li><li>POST without the CSRF header returns 403</li><li>sign-out makes `/auth/me` and `/scans` return 401</li></ul> |

### R3.4 Change review

The project is not a git repository. The working tree was compared file by file with the original archive (`threatscan-ai-main.zip`), extracted to a scratch folder.
- **Secret scan** of every added or modified file (values masked): only test fixtures (`*.test` accounts, `dummy-not-used`), sample phishing text, the demo token string and the built-in public default key. No real credentials.
- **Untouched:**
  - `backend/.env` (last modified 2026-10-26);
  - `models/user.py` (no schema change to existing tables);
  - the ML services;
  - the extension's `manifest.json`, so the test harnesses are not packaged.
- `backend/threatscan.db` was last written by your own running backend; every test used a temp database.
- No debug leftovers were added. The one `console.log` in the content script is from the original.
- Two regressions found and fixed during this round: missing dependencies (R3-8) and the Redis version requirement (R3-12).
- `backend/.env.example` now lists the new production settings, commented out.

### R3.5 Not verified (could not be executed here)

| Item | Why | Covered instead by |
|---|---|---|
| A real Redis server | None available in this environment | Store contract on memory and database; Redis error handling with an unreachable server; version gate with a stub. Run `TEST_REDIS_URL=… python test_state_store.py` before relying on Redis |
| Real Firebase Google popup and phone SMS | No Firebase project or credentials | Backend verification with real RS256-signed tokens (wrong project, expired, unverified email, forged signature) |
| The extension loaded in real Chrome on real Gmail | The built-in browser cannot load extensions, and no Gmail account was used | The real worker, content script and popup code, run in harnesses against a live scratch backend |
| A real HTTPS reverse proxy (nginx) and `Secure` cookies over TLS | No TLS endpoint here | Uvicorn proxy-header behaviour on real servers; the production cookie flags asserted in tests |
| 12-hour session expiry in real time | Duration | Expired-token rejection with crafted `exp` |

---

## 1. Round-1 fixes, re-verified

Nothing below is assumed fixed because round 1 said so. Each was re-checked against the current code.

| # | Issue | Status now | Evidence |
|---|---|---|---|
| C1 | Unauthenticated `/admin/*` | Fixed | `test_security: test_admin_api_requires_admin` (401 without credentials, 403 for non-admins); browser: non-admin `GET /admin/overview` → 403 |
| C2/C3 | IDOR on scan read, delete and export | Fixed | `test_scan_ownership`; browser: Alice's session gets 404 on Bob's scan for GET, export and DELETE |
| C4 | `/auth/firebase` trusted a client-supplied identity | Fixed; verification rewritten (§3) | `test_forged_firebase_rejected` |
| C5 | OTP returned in the response | Fixed; now requires `EXPOSE_DEV_OTP`, no SMTP configured, and not production | `test_otp_brute_force_guard` |
| C6 | OTP brute force | Fixed | `test_otp_brute_force_guard` |
| C7 | Default `SECRET_KEY` | **Still needs your action.** The `[SECURITY WARNING]` printed when tests ran from `backend/` with your `.env`, so it still appears unset. Production now refuses to start with the default | Startup check in `core/config.py` |
| C8 | Frontend admin email list | Fixed; the role comes only from `/auth/me` | Browser: admin account sees "Admin Console"; analyst account does not |
| C9 | History capped at 20, stop-gap `limit=500` | **Replaced** by server-side pagination and stats (§4) | Browser: 28 scans over 3 pages |
| C10/C11 | Silent 401s; unreadable errors | Fixed | Round-1 browser check; `fail()` unchanged |
| C12 | Shared demo Google account | **Resolved** (§3) | `test_demo_google_disabled` |
| C13–C19 | UI performance, layout and accessibility | Fixed in round 1; unchanged | — |

## 2. Round-1 open items: resolution

| # | Item | Resolution |
|---|---|---|
| P1 | JWT in `localStorage`/`sessionStorage` | Moved to an HttpOnly, SameSite=Strict cookie with a CSRF header check. The web app never sees the token. The extension keeps a bearer token in extension-only storage |
| P2 | No QR upload limit | Server-side size, signature, format and pixel limits, checked before decoding; 12 MB request-body cap |
| P3 | No auth rate limiting | Configurable limits on login, OTP send and OTP verify, plus per-account lockout and scan limits |
| P4 | CORS `*` | Exact allowlist from `CORS_ORIGINS`; none in production unless set |
| P5 | Routers mounted twice | Root mounts removed; only `/api/v1` remains (`test_duplicate_root_routes_removed`). The frontend, extension and tests all use `/api/v1` |
| P6 | In-memory OTP store | Moved to the shared store in round 3 (R3-1) |
| P7 | `/trends` sample data | Removed. Trends count only the signed-in user's scans and show an empty state when there are none |
| R2–R5 | Pagination, real Google auth, rate limits, lazy Firebase | Done (§4) |

## 3. Newly discovered in round 2 (all fixed)

| # | Finding | Type | Impact before the fix | Severity | Fix |
|---|---|---|---|---|---|
| N1 | Quadratic regexes in URL extraction (`<a …href…>(.*?)</a>`) and email header parsing (`[\w.-]+@…`) | Confirmed vulnerability (CPU DoS) | One 100 KB scan made of unclosed `<a href="x">` tags ran for over 5 minutes before I stopped it. A 100 KB `From:` header took about 96 s. This runs on the event loop, so **every user's requests stall** | High | A linear stdlib `HTMLParser` collects anchors, and the email regex only starts matching at token boundaries. A full 100 KB hostile scan now takes about 0.7 s (`test_input_parsing.py`) |
| N2 | Password squatting: anyone could start sign-up for someone else's email with their own password, and that password survived when the real owner later verified the address | Confirmed vulnerability (account takeover) | The squatter could sign in to the victim's account by password | High | A password chosen before the address was verified is discarded on verification. `send-otp` uses only the password from that request |
| N3 | Addresses in `ADMIN_EMAILS` were granted admin even when the account had never verified that address | Confirmed vulnerability (privilege escalation) | Registering an admin address without proving ownership gave admin | High | Admin via `ADMIN_EMAILS` needs `is_verified` (`test_unverified_admin_email_gets_no_admin`); the admin role filter matches. No default admin emails in production |
| N4 | Chrome extension: hardcoded shared account ("Dev Connect") and a mock-Google fallback in the background worker | Confirmed (shared credentials) | Scans from every extension user landed in one account | High | Removed. The user signs in with their own account in the popup. Without a token the worker returns `AUTH_REQUIRED` and Gmail shows a sign-in notice |
| N5 | A valid token for a deleted user silently re-created the account | Confirmed | Deleted accounts came back | Medium | No implicit account creation (`test_deleted_user_token_not_reprovisioned`) |
| N6 | Admin API accepted a session token in the URL (`?token=`) | Confirmed | Tokens leak into server logs, history and referrers | Medium | Removed |
| N7 | The email header parser took the first address anywhere in `From:` as the sender, which could be the attacker-chosen display name | Functional bug (detection) | `"service@paypal.com" <alerts@evil.xyz>` was analyzed as coming from paypal.com: the display-name spoof check never fired, and the Reply-To and Return-Path checks compared against the spoof | Medium | The `<address>` is the sender; the display name is checked against it |
| N8 | Gmail extension inserted sender, domain and server text into Gmail's DOM with `innerHTML`, unescaped | Potential risk (HTML injection) | Injected markup in Gmail; Gmail's CSP limits script execution | Medium | All interpolated values escaped |
| N9 | Extension "Dismiss" buttons used inline `onclick`, which Gmail's CSP blocks | Functional bug | Verdict banners could not be dismissed | Low | `addEventListener` |
| N10 | PDF export put user text (submitter, sender, subject, URLs) into ReportLab markup unescaped | Potential risk | Crafted input could break export or inject formatting | Low | XML-escaped |
| N11 | OTP email inserted the display name into HTML unescaped | Potential risk | HTML injection in the verification email | Low | HTML-escaped |
| N12 | The extension worker took the backend URL and token from the message payload, and accepted messages without checking the sender | Potential risk | Weaker trust boundary | Low | Both read from extension storage; the sender ID is checked |
| N13 | RDAP domain cache grew without bound | Performance | Slow memory growth with unique domains | Low | Capped at 10,000 entries |

## 4. Newly implemented

**Sessions**
- HttpOnly cookie sessions; `SameSite=Strict`; `Secure` in production.
- CSRF header check on cookie-authenticated state changes.
- Token `jti` and revocation on logout; sliding renewal; legacy stored tokens are cleared.

**Authentication**
- Real Firebase ID-token verification (Google popup and phone) with `google-auth`, requiring `email_verified`.
- Raw Google ID-token verification when `GOOGLE_CLIENT_ID` is set.
- Demo Google account only as a development opt-in.
- `/auth/providers` tells the UI which methods are actually available. Google is disabled with an explanation when none is.
- Constant-time password checks for unknown accounts.
- `/auth/register` disabled in production.
- `send-otp` returns 502 when the email cannot be sent.

**Rate limiting**
- Login per IP, failed logins per account (lockout without revealing whether the account exists), OTP send per address and per IP, OTP verify per IP, scans per user.
- All configurable; 429 responses carry `Retry-After`.

**Uploads and input**
- QR: size, file signature, matching image format and pixel-count checks before decoding.
- Decoding in a worker thread; QReader built once.
- Request-body cap; scan text cap; header field caps.
- At most 25 links analyzed per scan.

**CORS and headers**
- Exact allowlist.
- Security headers; HSTS in production.
- No API docs in production.
- Dev server binds to 127.0.0.1.

**History and dashboard**
- `GET /scans/page`: page, page size, channel, risk and search filters, total, per-tier counts.
- `GET /scans/stats`: totals and a daily timeline in the browser's local time zone.
- Owner-scoped trends.
- The UI uses debounced search, server pagination, loading, empty and error states, and a refresh after scans and deletes.

**Performance**
- Firebase SDK loaded only when the Phone tab or the Google button is used.
- Main bundle down from 600 KB to 488 KB.

**Chrome extension**
- Per-user sign-in and sign-out in the popup (sign-out revokes the token on the server).
- Expired tokens are dropped.
- Escaped banners; CSP-safe buttons.

## 5. Verification results

### Automated tests (run 2026-12-03 after all changes)

| Check | Result |
|---|---|
| `backend/test_security.py`: 15 security checks, in-process, temp DB | **PASS** 15/15 |
| `backend/test_admin_api.py`: admin authorization, temp DB | **PASS** |
| `backend/test_input_parsing.py`: parser correctness and 100 KB hostile input under 2 s | **PASS** |
| `backend/test_ml_inference.py` | **PASS** |
| Frontend `tsc -b` | **PASS** |
| Frontend lint (`oxlint`) | **PASS** (one existing `only-export-components` warning) |
| Frontend production build | **PASS** |
| Extension JS syntax (`node --check`, 3 files) | **PASS** |
| `test_scan.py`, `test_auth.py`, `test_admin.py` | **Not run**: they target a live server and `test_admin.py` writes to `threatscan.db` directly |

### Browser verification

Run in the built-in browser against a scratch backend (temp DB, port 8600) and a second Vite dev server proxied to it. Your own servers and data were not used.
Test accounts: an admin, Alice (29 scans), and Bob (3 scans).

| Area | What was checked in the browser | Result |
|---|---|---|
| Password sign-in | Wrong password gives a generic "Invalid email or password."; the right one opens the dashboard | **Pass** |
| Email-code sign-in | Code requested and entered (dev code read from the scratch API response); signed in | **Pass** |
| Token storage | `document.cookie` empty (HttpOnly); `localStorage` and `sessionStorage` empty | **Pass** |
| CSRF | Own-scan DELETE without the header → 403 | **Pass** |
| Sign-out | `/auth/logout` 200; afterwards `/auth/me` and history → 401; landing page shown | **Pass** |
| Roles | Analyst: no Admin Console, menu shows ANALYST, `/admin/overview` 403. Admin: Admin Console shown, totals 3 users and 32 scans (= 29 + 3) | **Pass** |
| Dashboard | Total 28, threats 17 and tier split matched `/scans/page`; empty states for an account with no scans | **Pass** |
| History > 20 scans | "Showing 1–10 of 28", pages 1/3 to 3/3, last page 8 rows, Next disabled | **Pass** |
| Filters | Critical: 11 results, back to page 1. WhatsApp: 6 results, only WhatsApp rows, chip counts updated | **Pass** |
| Search | Scan-ID search finds 1; no match gives "No scans match these filters" | **Pass** |
| Ownership | Bob's scan from Alice's session: GET 404, export 404, DELETE 404; Bob's scans never listed | **Pass** |
| QR: wrong type | `.txt` rejected in the UI | **Pass** |
| QR: oversized | 6 MB rejected in the UI; sent past the UI, the server returns 413 | **Pass** |
| QR: invalid content | Text bytes named `.png`: server 400, "Unsupported file type…", shown in the UI | **Pass** |
| QR: valid | Generated QR decoded to its URL, scored, and added to history and stats | **Pass** |
| Firebase lazy load | No Firebase SDK on the landing page, sign-in dialog, dashboard, history, trends or admin. `firebase_app.js` and `firebase_auth.js` load only after the Phone tab opens (tested with dummy, non-secret Firebase config) | **Pass** |
| Google button | Without providers: disabled with "Google sign-in isn't set up on this server yet." | **Pass** |
| Console | Only the expected 4xx from the tests above, plus 502s while the scratch backend restarted; no JS exceptions | **Pass** |

**Not verified in the browser (could not be executed here):**
- Real Google popup and phone SMS sign-in: no Firebase credentials in this environment. Covered only by backend tests: forged tokens rejected, verified-email rule.
- Firebase load-failure message: covered by code review only.
- The Chrome extension in real Chrome and Gmail: the built-in browser cannot load extensions. Covered only by syntax checks and code review.
- `Secure` cookies over HTTPS in production mode.
- Session expiry after 12 h.
- The 401 → sign-in prompt was verified in round 1, not again in round 2.

**Observed:** a 13 MB upload through the Vite dev proxy ended in a connection reset instead of a readable 413, because the backend answers before the client finishes sending. Sent directly to the backend, it returned 413 "Request too large (max 12 MB)". The UI's 5 MB check prevents this for normal users.

## 6. Remaining risks (current, after round 3)

| Risk | Impact | Severity | Mitigation / next step |
|---|---|---|---|
| `SECRET_KEY` appears to be the default in your `.env` | Anyone with the repo can forge sessions on a dev deployment | High (until set) | Set it (SECURITY.md §1). Production refuses to start without it |
| Redis backend never run against a real server | Unknown behaviour on your Redis version or provider | Medium | Run `TEST_REDIS_URL=… python test_state_store.py` against a disposable Redis 7+, or keep the database store |
| Firebase and the extension untested in their real environments | A configuration slip would show only in production | Medium | Follow SECURITY.md §7 and test with Firebase test numbers. Load the unpacked extension in Chrome and sign in once |
| The extension's `host_permissions` list only localhost | The extension cannot reach a production server | Medium (deployment blocker for the extension) | Add the production HTTPS origin to `manifest.json` before publishing |
| Losing the security store (Redis without persistence) | Logged-out tokens become valid again until they expire | Low | Redis AOF/RDB, or the database store; rotate `SECRET_KEY` after an incident |
| Account lockout can be triggered by others | 5 wrong passwords lock that account's password sign-in for 15 min (email-code sign-in still works) | Low | Accepted trade-off; tune `RATE_LIMIT_LOGIN_FAILURES_PER_ACCOUNT` |
| Scan CPU work (ML and classification) runs on the event loop | A maximum-size scan delays that worker's other requests by about 0.5 s | Low | Per-user scan limit; several workers; offload to a thread or queue if load grows |
| Extension token in `chrome.storage.local` | Readable by anything that compromises the extension itself | Low | Standard for extensions; 12 h lifetime; revoked on sign-out and on server change |
| Benchmark metrics are a static response (round-1 P8) | May not reflect current models | Low | Generate from an evaluation run |
| The plaintext URL regex also picks up fragments from raw HTML (e.g. `…&amp`) | Duplicate link entries in reports | Low | Pre-existing, cosmetic |

## 7. Future work

1. Run the ML pipeline in a worker thread or task queue.
2. Publish the extension with the production origin in `host_permissions`, HTTPS only.
3. Run all `test_*.py` suites under pytest in CI, with a Redis service for the store contract.
4. Optional: a Content-Security-Policy header for the built frontend at the reverse proxy.

---

## Appendix A: Round-1 findings (original table)

| # | Identified flaw | Priority | Round-1 status |
|---|---|---|---|
| C1 | `/admin/*` answered requests with no credentials | Critical | Fixed |
| C2 | IDOR on `GET`/`DELETE /scans/{id}` | Critical | Fixed |
| C3 | IDOR on `/scans/{id}/export` | Critical | Fixed |
| C4 | `/auth/firebase` trusted client-supplied identity | Critical | Fixed |
| C5 | `send-otp` returned the code whenever SMTP was missing | High | Fixed |
| C6 | OTP had no attempt limit, plain compare | High | Fixed |
| C7 | Default `SECRET_KEY` | High | Needs your action |
| C8 | Hardcoded frontend admin list drifted from backend | High | Fixed |
| C9 | History capped at 20 rows | High | Stop-gap (replaced in round 2) |
| C10 | Silent 401s | Medium | Fixed |
| C11 | `[object Object]` errors | Medium | Fixed |
| C12 | Mock Google, one shared account | Medium | UI label only (resolved in round 2) |
| C13 | Blur/animation lag | Medium | Fixed |
| C14 | 1.07 MB bundle | Medium | Fixed (600 KB) |
| C15 | Invisible report tab panels | Low | Fixed |
| C16 | "Get started" opened the wrong tab | Low | Fixed |
| C17 | Dead phone-OTP client methods | Low | Fixed |
| C18 | Layout overflow | Low | Fixed |
| C19 | Unlabeled channel radios | Low | Fixed |
