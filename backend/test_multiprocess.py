"""Real-server tests: security state shared across processes, surviving restarts, and proxy-header trust.

    python test_multiprocess.py

Starts throwaway uvicorn servers on ports 8611-8616 against temporary SQLite files (never threatscan.db),
with SMTP disabled. Takes a minute or two because each server loads the ML models.
"""
import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

import httpx

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.environ.get("THREATSCAN_MP_TMP") or tempfile.mkdtemp(prefix="threatscan-mp-")
os.environ["THREATSCAN_MP_TMP"] = TMP  # --hammer child processes use the same scratch folder
PASSWORD = "Multi-proc-pass-1"
SECRET = secrets.token_hex(32)


def env(db: str, **extra) -> dict:
    e = dict(os.environ)
    e.update({
        "DATABASE_URL": "sqlite+aiosqlite:///" + os.path.join(TMP, db).replace("\\", "/"),
        "ENVIRONMENT": "development", "SECRET_KEY": SECRET, "SMTP_USER": " ", "SMTP_PASSWORD": " ",
        "EXPOSE_DEV_OTP": "true", "SECURITY_STORE": "", "REDIS_URL": "", "PYTHONDONTWRITEBYTECODE": "1",
        "RATE_LIMIT_LOGIN_FAILURES_PER_ACCOUNT": "5/900",
    })
    e.pop("FORWARDED_ALLOW_IPS", None)
    e.update(extra)
    return e


def start(port: int, db: str, *args, **extra) -> subprocess.Popen:
    # Own process group: on Windows uvicorn's multi-worker shutdown sends Ctrl-C to its whole group
    flags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port), *args],
                         cwd=HERE, env=env(db, **extra), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
    for _ in range(180):
        try:
            if httpx.get(f"http://127.0.0.1:{port}/", timeout=1).status_code == 200:
                return p
        except httpx.HTTPError:
            pass
        if p.poll() is not None:
            raise RuntimeError(f"server on {port} exited with {p.returncode}")
        time.sleep(0.5)
    raise RuntimeError(f"server on {port} did not start")


def stop(*procs):
    for p in procs:
        if os.name == "nt":
            # Kill the whole tree: --workers children would otherwise outlive the supervisor
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        else:
            p.terminate()
    for p in procs:
        try:
            p.wait(timeout=20)
        except subprocess.TimeoutExpired:
            p.kill()


def api(port: int) -> str:
    return f"http://127.0.0.1:{port}/api/v1"


def make_account(port: int, email: str) -> None:
    r = httpx.post(f"{api(port)}/auth/send-otp", json={"email": email, "password": PASSWORD}, timeout=30)
    r.raise_for_status()
    httpx.post(f"{api(port)}/auth/verify-otp", json={"email": email, "otp": r.json()["demo_otp"]}, timeout=30).raise_for_status()


def login(port: int, email: str, password: str = PASSWORD, **headers) -> httpx.Response:
    # A new connection per request, as separate clients would make
    return httpx.post(f"{api(port)}/auth/login", json={"email": email, "password": password}, headers=headers, timeout=30)


def check(label: str, ok: bool, detail="") -> bool:
    print(f"{'PASS' if ok else 'FAIL'}  {label}" + (f"  ({detail})" if detail and not ok else ""), flush=True)
    return ok


def hammer_child(db: str, op: str, key: str, n: int, start_at: float) -> None:
    """Child-process entry: runs `op` n times on the database store, starting at the same instant as its siblings."""
    os.environ.update(env(db))
    sys.path.insert(0, HERE)
    import asyncio
    from app.core.database import init_db
    from app.core.state_store import DatabaseStore

    async def run():
        await init_db()
        s, out = DatabaseStore(), []
        time.sleep(max(0.0, start_at - time.time()))
        for _ in range(n):
            if op == "incr":
                out.append((await s.incr(key, 600))[0])
            elif op == "pop":
                out.append(await s.pop(key))
            elif op == "set":
                await s.set(key, "code-digest", 600)
            elif op == "count":
                out.append((await s.count(key))[0])
        print(json.dumps(out))
    asyncio.run(run())


def hammer(db: str, op: str, key: str, n: int = 1, procs: int = 1) -> list:
    """Runs `procs` separate OS processes against one database at once; returns every result they got."""
    start_at = time.time() + 4  # after every child has imported and connected
    ps = [subprocess.Popen([sys.executable, __file__, "--hammer", db, op, key, str(n), str(start_at)], cwd=HERE,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(procs)]
    out = []
    for p in ps:
        stdout, stderr = p.communicate(timeout=120)
        if p.returncode:
            raise RuntimeError(f"hammer child failed: {stderr[-500:]}")
        out += json.loads(stdout.strip().splitlines()[-1])
    return out


def database_store_atomicity(results: list) -> None:
    db = "atomic.db"
    hammer(db, "count", "prime")  # creates the table before the concurrent runs
    got = hammer(db, "incr", "rl:burst", n=100, procs=4)
    results.append(check("database store: 400 concurrent increments from 4 processes are exact (1..400, no repeats)",
                         sorted(got) == list(range(1, 401)), f"{len(got)} results, {len(set(got))} distinct, max {max(got)}"))
    hammer(db, "set", "otp:race")
    got = hammer(db, "pop", "otp:race", procs=6)
    results.append(check("database store: one email code popped by 6 processes at once is redeemed exactly once",
                         sum(1 for v in got if v) == 1, got))
    got = hammer(db, "count", "rl:burst")  # a fresh process: the counter persisted
    results.append(check("database store: counter is intact after every writer exited", got == [400], got))


def concurrent_wrong_logins(ports: list[int], email: str, n: int = 30) -> list[int]:
    with ThreadPoolExecutor(n) as pool:
        return list(pool.map(lambda i: login(ports[i % len(ports)], email, f"wrong{i}").status_code, range(n)))


def main() -> int:
    results = []
    database_store_atomicity(results)

    # A generous per-IP limit so only the per-account limit is under test (every request comes from 127.0.0.1)
    a = start(8611, "shared.db", RATE_LIMIT_LOGIN_PER_IP="1000/300")
    b = start(8612, "shared.db", RATE_LIMIT_LOGIN_PER_IP="1000/300")
    try:
        make_account(8611, "burst@mp.test")
        codes = concurrent_wrong_logins([8611, 8612], "burst@mp.test")
        results.append(check("30 concurrent wrong passwords split across 2 processes: exactly 5 checked, rest 429",
                             codes.count(401) == 5 and codes.count(429) == 25, sorted(codes)))

        make_account(8611, "multi@mp.test")
        token = login(8611, "multi@mp.test").json()["access_token"]
        h = {"Authorization": f"Bearer {token}"}
        results.append(check("token from process A works on process B",
                             httpx.get(f"{api(8612)}/auth/me", headers=h).status_code == 200))
        httpx.post(f"{api(8612)}/auth/logout", headers=h).raise_for_status()
        results.append(check("logout on B revokes the token on A",
                             httpx.get(f"{api(8611)}/auth/me", headers=h).status_code == 401))

        codes = [login(8611 if i % 2 == 0 else 8612, "multi@mp.test", "wrong").status_code for i in range(6)]
        results.append(check("failed-login limit is shared across processes (5 then 429)",
                             codes == [401] * 5 + [429], codes))

        pending = httpx.post(f"{api(8611)}/auth/send-otp", json={"email": "later@mp.test", "password": PASSWORD}).json()["demo_otp"]
    finally:
        stop(a, b)

    a = start(8611, "shared.db")
    try:
        results.append(check("revoked token stays revoked after a restart",
                             httpx.get(f"{api(8611)}/auth/me", headers=h).status_code == 401))
        results.append(check("account lockout survives a restart",
                             login(8611, "multi@mp.test").status_code == 429))
        r = httpx.post(f"{api(8611)}/auth/verify-otp", json={"email": "later@mp.test", "otp": pending})
        results.append(check("email code issued before the restart still verifies", r.status_code == 200, r.text))
    finally:
        stop(a)

    w = start(8613, "workers.db", "--workers", "2", RATE_LIMIT_LOGIN_PER_IP="1000/300")
    try:
        make_account(8613, "workers@mp.test")
        codes = [login(8613, "workers@mp.test", "wrong").status_code for _ in range(8)]
        results.append(check("--workers 2: lockout after exactly 5 failures", codes == [401] * 5 + [429] * 3, codes))
        token = login(8613, "workers@mp.test")
        results.append(check("--workers 2: locked account refuses even the right password", token.status_code == 429))
        make_account(8613, "wburst@mp.test")
        codes = concurrent_wrong_logins([8613], "wburst@mp.test")
        results.append(check("--workers 2: 30 concurrent wrong passwords, exactly 5 checked",
                             codes.count(401) == 5 and codes.count(429) == 25, sorted(codes)))
    finally:
        stop(w)

    # Peer 127.0.0.1 is NOT a trusted proxy: X-Forwarded-For must be ignored
    u = start(8614, "proxy-untrusted.db", "--proxy-headers", "--forwarded-allow-ips", "10.9.9.9",
              RATE_LIMIT_LOGIN_PER_IP="3/300")
    try:
        codes = [login(8614, f"x{i}@mp.test", "pw", **{"X-Forwarded-For": f"198.51.100.{i}"}).status_code for i in range(4)]
        results.append(check("untrusted peer: spoofed X-Forwarded-For ignored (4th login 429)", codes == [401, 401, 401, 429], codes))
    finally:
        stop(u)

    # Peer 127.0.0.1 IS the trusted proxy, which appends the real client after whatever the client sent
    t = start(8615, "proxy-trusted.db", "--proxy-headers", "--forwarded-allow-ips", "127.0.0.1",
              RATE_LIMIT_LOGIN_PER_IP="3/300")
    try:
        codes = [login(8615, f"y{i}@mp.test", "pw", **{"X-Forwarded-For": f"6.6.6.{i}, 203.0.113.7"}).status_code for i in range(4)]
        results.append(check("trusted proxy: client-prepended values can't change the key (4th login 429)",
                             codes == [401, 401, 401, 429], codes))
        codes = [login(8615, f"z{i}@mp.test", "pw", **{"X-Forwarded-For": f"203.0.113.{100 + i}"}).status_code for i in range(4)]
        results.append(check("trusted proxy: distinct real clients get separate limits", codes == [401] * 4, codes))
    finally:
        stop(t)

    print(f"\n{sum(results)}/{len(results)} multi-process checks passed")
    return 0 if all(results) else 1


def test_multiprocess():
    assert main() == 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--hammer":
        hammer_child(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), float(sys.argv[6]))
    else:
        sys.exit(main())
