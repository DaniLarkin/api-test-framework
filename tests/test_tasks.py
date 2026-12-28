import pytest

from framework import factories
from framework.client import ApiClient
from framework.schemas import TASK, TASK_PAGE, assert_schema


# ---------- happy paths ----------
@pytest.mark.smoke
def test_create_task(api):
    payload = factories.task(priority="high")
    r = api.post("/tasks", json=payload)
    assert r.status_code == 201
    body = r.json()
    assert_schema(body, TASK)
    assert {k: body[k] for k in payload} == payload
    assert body["done"] is False


@pytest.mark.smoke
def test_full_crud_lifecycle(api):
    task_id = api.post("/tasks", json=factories.task()).json()["id"]
    assert api.get(f"/tasks/{task_id}").status_code == 200
    updated = api.patch(f"/tasks/{task_id}", json={"done": True, "priority": "low"}).json()
    assert updated["done"] is True and updated["priority"] == "low"
    assert api.delete(f"/tasks/{task_id}").status_code == 204
    assert api.get(f"/tasks/{task_id}").status_code == 404


def test_defaults_are_applied(api):
    body = api.post("/tasks", json={"title": "Only a title"}).json()
    assert body["priority"] == "medium" and body["due_date"] is None


def test_patch_only_changes_sent_fields(api):
    created = api.post("/tasks", json=factories.task(priority="high")).json()
    updated = api.patch(f"/tasks/{created['id']}", json={"done": True}).json()
    assert {**created, "done": True} == updated


# ---------- validation (negative tests) ----------
@pytest.mark.parametrize("payload, field", [
    ({"title": ""}, "title"),
    ({"title": "x" * 121}, "title"),
    ({"title": "Ok", "priority": "urgent"}, "priority"),
    ({"title": "Ok", "due_date": "31/12/2026"}, "due_date"),
    ({"priority": "low"}, "title"),
])
def test_create_rejects_invalid_data(api, payload, field):
    r = api.post("/tasks", json=payload)
    assert r.status_code == 422
    assert field in str(r.json()["detail"])


def test_boundary_title_length_is_accepted(api):
    assert api.post("/tasks", json={"title": "x" * 120}).status_code == 201


@pytest.mark.xfail(strict=True, reason="BUG-001: PATCH accepts an empty title (see docs/bug-reports.md)")
def test_update_rejects_empty_title(api):
    task_id = api.post("/tasks", json=factories.task()).json()["id"]
    assert api.patch(f"/tasks/{task_id}", json={"title": ""}).status_code == 422


def test_not_found(api):
    assert api.get("/tasks/999999").status_code == 404


# ---------- listing ----------
def test_list_schema_and_filter(api):
    for i in range(3):
        t = api.post("/tasks", json=factories.task()).json()
        if i == 0:
            api.patch(f"/tasks/{t['id']}", json={"done": True})
    body = api.get("/tasks", params={"done": False}).json()
    assert_schema(body, TASK_PAGE)
    assert body["total"] == 2 and all(not t["done"] for t in body["items"])


@pytest.mark.xfail(strict=True, reason="BUG-002: page returns size + 1 items (see docs/bug-reports.md)")
def test_pagination_respects_page_size(api):
    for _ in range(7):
        api.post("/tasks", json=factories.task())
    page1 = api.get("/tasks", params={"size": 5, "page": 1}).json()
    assert len(page1["items"]) == 5


def test_pagination_covers_every_item_once(api):
    ids = {api.post("/tasks", json=factories.task()).json()["id"] for _ in range(7)}
    seen = []
    for page in (1, 2):
        seen += [t["id"] for t in api.get("/tasks", params={"size": 5, "page": page}).json()["items"]]
    assert ids <= set(seen)  # no task is ever skipped between pages


# ---------- security / isolation ----------
def test_users_cannot_access_each_others_tasks(api, base_url):
    from target_api.app import USERS
    USERS["other@example.com"] = "Other123!"
    task_id = api.post("/tasks", json=factories.task()).json()["id"]
    other = ApiClient(base_url).login("other@example.com", "Other123!")
    assert other.get(f"/tasks/{task_id}").status_code == 404
    assert other.patch(f"/tasks/{task_id}", json={"done": True}).status_code == 404
    assert other.delete(f"/tasks/{task_id}").status_code == 404
    assert task_id not in [t["id"] for t in other.get("/tasks").json()["items"]]


# ---------- performance ----------
@pytest.mark.smoke
def test_response_time_within_sla(api, sla_ms):
    api.get("/tasks")
    assert api.last_elapsed_ms < sla_ms, f"GET /tasks took {api.last_elapsed_ms:.0f} ms (SLA {sla_ms:.0f} ms)"
