"""Production entry point: python serve.py

Runs uvicorn with proxy headers trusted only from the addresses in TRUSTED_PROXY_IPS, so X-Forwarded-For
is ignored from anyone else and clients cannot pick their own IP (which keys the rate limits).

Environment:
  HOST               bind address (default 127.0.0.1: only the reverse proxy on this host can connect)
  PORT               default 8000
  WEB_CONCURRENCY    worker processes (default 2). Safe with several workers: security state is shared
  TRUSTED_PROXY_IPS  comma-separated proxy IPs/CIDRs allowed to set X-Forwarded-For (default 127.0.0.1).
                     Never "*".
"""
import os
import sys

import uvicorn


def main() -> None:
    trusted = os.getenv("TRUSTED_PROXY_IPS", "127.0.0.1").strip()
    if not trusted or trusted == "*" or "*" in trusted.split(","):
        sys.exit("TRUSTED_PROXY_IPS must list your reverse proxy addresses; '*' would let any client spoof its IP.")
    os.environ.setdefault("ENVIRONMENT", "production")
    uvicorn.run(
        "app.main:app",
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
        workers=int(os.getenv("WEB_CONCURRENCY", "2")),
        proxy_headers=True,
        forwarded_allow_ips=trusted,
        server_header=False,
        date_header=False,
        log_level=os.getenv("LOG_LEVEL", "info"),
        timeout_keep_alive=5,
    )


if __name__ == "__main__":
    main()
