"""Test data factories: valid data by default, override only what each test cares about."""
import itertools
from datetime import date, timedelta

_seq = itertools.count(1)


def task(**overrides) -> dict:
    n = next(_seq)
    return {"title": f"Test task {n}", "priority": "medium",
            "due_date": (date.today() + timedelta(days=7)).isoformat()} | overrides
