# ✅ API Test Framework: pytest + httpx + JSON Schema

A reusable framework for **automated REST API testing**, shown testing a sample Task Manager API.
It found **2 real bugs** in that API, documented in [`docs/bug-reports.md`](docs/bug-reports.md) the way I report
them to development teams.

![CI](../../actions/workflows/ci.yml/badge.svg)

![Demo](docs/demo.gif)

*Demo of the project running. Full-quality video: [docs/demo.mp4](docs/demo.mp4)*

```
26 passed, 2 xfailed in 0.9s
XFAIL test_update_rejects_empty_title    - BUG-001: PATCH accepts an empty title
XFAIL test_pagination_respects_page_size - BUG-002: page returns size + 1 items
```

## What the suite covers (28 tests)

| Area | Examples |
|---|---|
| **Smoke** | login, create task, full CRUD lifecycle, response time |
| **Auth** | bad credentials, every endpoint requires a token, invalid token |
| **Contract** | every response validated against a **JSON Schema** (no missing, extra or mistyped fields) |
| **Validation** | empty/too-long title, invalid enum, wrong date format, missing field, boundary values |
| **Behavior** | defaults, PATCH only changes sent fields, filters, pagination |
| **Security** | users can't read, update or delete each other's data |
| **Performance** | response time under an SLA (`SLA_MS`, default 500 ms) |

## Framework design

```
framework/client.py      API client: base URL, auth, timing, request/response logging on failure
framework/schemas.py     JSON Schemas + readable schema-violation messages
framework/factories.py   test data factories: valid by default, override what matters
conftest.py              fixtures: environment, logged-in client, data isolation (reset per test)
tests/                   test cases, grouped by area, with smoke markers
target_api/              the sample API under test (with 2 planted bugs)
```

- **Environment-agnostic**: runs against the local sample by default, or any environment with `BASE_URL`.
- **Known bugs as strict xfail**: the suite stays green while a bug is open and fails as soon as it's fixed,
  so the test gets promoted to a regression test.
- **HTML report** for non-technical stakeholders, uploaded by CI as an artifact.

## How to run

```bash
pip install -r requirements.txt
pytest                                   # everything
pytest -m smoke                          # critical checks only
pytest --html=report.html --self-contained-html
BASE_URL=https://staging.example.com API_USER=... API_PASSWORD=... pytest
```

## Stack

Python · pytest · httpx · jsonschema · pytest-html · FastAPI (sample API) · GitHub Actions

---
Built by **Danielli Larkin**: Senior QA Automation Engineer, 10 years in QA and 8 in test automation.
