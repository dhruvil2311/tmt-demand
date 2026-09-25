from __future__ import annotations

import os
from collections import defaultdict, deque
from threading import Lock
from time import monotonic

from fastapi import Header, HTTPException, status

_WINDOW_SECONDS = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))
_MAX_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "60"))
_BUCKETS: dict[str, deque[float]] = defaultdict(deque)
_LOCK = Lock()


def require_api_access(x_api_key: str | None = Header(default=None)) -> None:
    """Require a configured API key unless DEMO_MODE explicitly permits public demo access."""
    demo_mode = os.getenv("DEMO_MODE", "false").lower() == "true"
    expected = os.getenv("API_KEY", "").strip()
    if demo_mode:
        return
    if not expected or x_api_key != expected:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")


def rate_limit(identifier: str) -> None:
    """Small in-process limiter; use Redis-backed controls at multi-instance scale."""
    now = monotonic()
    with _LOCK:
        bucket = _BUCKETS[identifier]
        while bucket and now - bucket[0] >= _WINDOW_SECONDS:
            bucket.popleft()
        if len(bucket) >= _MAX_REQUESTS:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        bucket.append(now)


def require_admin_access(x_api_key: str | None = Header(default=None)) -> None:
    expected = os.getenv("API_KEY", "").strip()
    if not expected or x_api_key != expected:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")
