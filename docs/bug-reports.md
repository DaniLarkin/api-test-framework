# Bug reports: Task Manager API

Found by the automated suite. Each bug has a test marked `xfail(strict=True)`: the suite stays green while the
bug exists, and **turns red when the bug is fixed**, reminding the team to remove the marker so the test
protects against regressions.

---

## BUG-001: PATCH /tasks/{id} accepts an empty title

| | |
|---|---|
| **Severity** | Medium (data quality) |
| **Endpoint** | `PATCH /tasks/{id}` |
| **Test** | `tests/test_tasks.py::test_update_rejects_empty_title` |

**Steps to reproduce**
1. `POST /login` with a valid user and get the token.
2. `POST /tasks` with `{"title": "Buy milk"}` and note the `id`.
3. `PATCH /tasks/{id}` with `{"title": ""}`.

**Expected:** `422 Unprocessable Entity`, the same rule as `POST /tasks` (title must have 1–120 characters).
**Actual:** `200 OK`; the task is saved with an empty title and shows up blank in the UI.

**Root cause (suggested):** `TaskUpdate.title` has `max_length=120` but no `min_length=1`.

---

## BUG-002: GET /tasks returns one item more than the page size

| | |
|---|---|
| **Severity** | High (every paginated screen shows duplicates) |
| **Endpoint** | `GET /tasks?page=&size=` |
| **Test** | `tests/test_tasks.py::test_pagination_respects_page_size` |

**Steps to reproduce**
1. Create 7 tasks.
2. `GET /tasks?size=5&page=1` → **6 items** (expected 5).
3. `GET /tasks?size=5&page=2` → items 6 and 7. Item 6 appears on **both** pages.

**Expected:** at most `size` items per page, no item on two pages.
**Actual:** `size + 1` items; the last item of each page is repeated on the next one.

**Root cause (suggested):** off-by-one in the slice: `items[start:start + size + 1]`.
