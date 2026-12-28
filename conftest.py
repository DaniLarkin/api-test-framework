"""Fixtures. By default the target API is started locally; set BASE_URL to test any other environment:

    BASE_URL=https://staging.example.com pytest
"""
import os
import socket
import threading
import time

import pytest
import uvicorn

from framework.client import ApiClient

USER = (os.getenv("API_USER", "qa@example.com"), os.getenv("API_PASSWORD", "Passw0rd!"))
SLA_MS = float(os.getenv("SLA_MS", "500"))


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def base_url():
    if os.getenv("BASE_URL"):
        yield os.environ["BASE_URL"]
        return
    from target_api.app import app
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True


@pytest.fixture
def anon(base_url):
    return ApiClient(base_url)


@pytest.fixture
def api(base_url):
    client = ApiClient(base_url).login(*USER)
    client.post("/reset")  # isolate tests: every test starts with no tasks
    return client


@pytest.fixture
def sla_ms():
    return SLA_MS
