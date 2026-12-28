"""The system under test: a small Task Manager API.

It ships with TWO intentional bugs so the framework can show how defects are found and reported
(see docs/bug-reports.md). In a real engagement this would be the client's API, and the tests would
point to it via BASE_URL.
"""
from __future__ import annotations

import itertools
from datetime import date

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Task Manager API")
USERS = {"qa@example.com": "Passw0rd!"}
TOKENS: dict[str, str] = {}
TASKS: dict[int, dict] = {}
_ids = itertools.count(1)


class Login(BaseModel):
    email: str
    password: str


class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    priority: str = Field("medium", pattern="^(low|medium|high)$")
    due_date: date | None = None


class TaskUpdate(BaseModel):
    title: str | None = Field(None, max_length=120)  # BUG-001: missing min_length=1, so "" is accepted
    priority: str | None = Field(None, pattern="^(low|medium|high)$")
    done: bool | None = None


def user(authorization: str = Header("")) -> str:
    token = authorization.removeprefix("Bearer ")
    if token not in TOKENS:
        raise HTTPException(401, "Unauthorized")
    return TOKENS[token]


@app.post("/reset")
def reset():
    TASKS.clear()
    return {"ok": True}


@app.post("/login")
def login(body: Login):
    if USERS.get(body.email) != body.password:
        raise HTTPException(401, "Invalid credentials")
    token = f"tok-{len(TOKENS) + 1}"
    TOKENS[token] = body.email
    return {"token": token}


@app.post("/tasks", status_code=201)
def create(body: TaskIn, owner: str = Depends(user)):
    task = {"id": next(_ids), "owner": owner, "done": False, **body.model_dump(mode="json")}
    TASKS[task["id"]] = task
    return task


@app.get("/tasks")
def list_tasks(owner: str = Depends(user), page: int = Query(1, ge=1), size: int = Query(10, ge=1, le=50),
               done: bool | None = None):
    items = [t for t in TASKS.values() if t["owner"] == owner and (done is None or t["done"] == done)]
    start = (page - 1) * size
    return {"items": items[start:start + size + 1], "total": len(items), "page": page, "size": size}  # BUG-002: +1


@app.get("/tasks/{task_id}")
def read(task_id: int, owner: str = Depends(user)):
    task = TASKS.get(task_id)
    if not task or task["owner"] != owner:
        raise HTTPException(404, "Task not found")
    return task


@app.patch("/tasks/{task_id}")
def update(task_id: int, body: TaskUpdate, owner: str = Depends(user)):
    task = read(task_id, owner)
    task.update(body.model_dump(exclude_unset=True))
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete(task_id: int, owner: str = Depends(user)):
    read(task_id, owner)
    del TASKS[task_id]
