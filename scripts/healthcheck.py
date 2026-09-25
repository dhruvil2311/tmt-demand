from __future__ import annotations

import os
import sys
import urllib.request

url = os.getenv("HEALTHCHECK_URL", "http://localhost:8000/health/ready")
try:
    with urllib.request.urlopen(url, timeout=10) as response:
        if response.status != 200:
            raise SystemExit(1)
        print(response.read().decode())
except Exception as exc:
    print(f"healthcheck failed: {exc}")
    raise SystemExit(1)
