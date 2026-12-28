"""API client used by every test: base URL from config, auth header, timing, and request/response logging
so a failing test always shows exactly what was sent and received."""
from __future__ import annotations

import json
import logging
import time

import httpx

log = logging.getLogger("api")


class ApiClient:
    def __init__(self, base_url: str, timeout: float = 10.0):
        self.http = httpx.Client(base_url=base_url, timeout=timeout)
        self.token: str | None = None
        self.last_elapsed_ms: float = 0.0

    def login(self, email: str, password: str) -> "ApiClient":
        self.token = self.request("POST", "/login", json={"email": email, "password": password}).json()["token"]
        return self

    def request(self, method: str, path: str, **kwargs) -> httpx.Response:
        headers = kwargs.pop("headers", {})
        if self.token:
            headers.setdefault("Authorization", f"Bearer {self.token}")
        start = time.perf_counter()
        response = self.http.request(method, path, headers=headers, **kwargs)
        self.last_elapsed_ms = (time.perf_counter() - start) * 1000
        log.info("%s %s %s -> %s (%.0f ms)\n  response: %s", method, path,
                 json.dumps(kwargs.get("json")) if "json" in kwargs else "", response.status_code,
                 self.last_elapsed_ms, response.text[:500])
        return response

    def get(self, path, **kw):
        return self.request("GET", path, **kw)

    def post(self, path, **kw):
        return self.request("POST", path, **kw)

    def patch(self, path, **kw):
        return self.request("PATCH", path, **kw)

    def delete(self, path, **kw):
        return self.request("DELETE", path, **kw)
