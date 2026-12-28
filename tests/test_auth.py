import pytest

from framework.schemas import ERROR, assert_schema


@pytest.mark.smoke
def test_login_returns_token(anon):
    r = anon.post("/login", json={"email": "qa@example.com", "password": "Passw0rd!"})
    assert r.status_code == 200 and r.json()["token"]


@pytest.mark.parametrize("email, password", [
    ("qa@example.com", "wrong"),
    ("nobody@example.com", "Passw0rd!"),
    ("QA@EXAMPLE.COM ", "Passw0rd!"),
    ("", ""),
])
def test_login_rejects_bad_credentials(anon, email, password):
    r = anon.post("/login", json={"email": email, "password": password})
    assert r.status_code == 401
    assert_schema(r.json(), ERROR)


@pytest.mark.parametrize("method, path", [("GET", "/tasks"), ("POST", "/tasks"), ("GET", "/tasks/1"),
                                          ("PATCH", "/tasks/1"), ("DELETE", "/tasks/1")])
def test_every_task_endpoint_requires_auth(anon, method, path):
    assert anon.request(method, path, json={}).status_code == 401


def test_invalid_token_is_rejected(anon):
    assert anon.get("/tasks", headers={"Authorization": "Bearer fake"}).status_code == 401
