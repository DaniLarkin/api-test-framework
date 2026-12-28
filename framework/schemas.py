"""JSON Schemas: contract tests fail if the API adds, removes or changes the type of a field."""
from jsonschema import Draft202012Validator

TASK = {
    "type": "object",
    "required": ["id", "owner", "title", "priority", "due_date", "done"],
    "additionalProperties": False,
    "properties": {
        "id": {"type": "integer", "minimum": 1},
        "owner": {"type": "string"},
        "title": {"type": "string", "minLength": 1, "maxLength": 120},
        "priority": {"enum": ["low", "medium", "high"]},
        "due_date": {"type": ["string", "null"], "format": "date"},
        "done": {"type": "boolean"},
    },
}

TASK_PAGE = {
    "type": "object",
    "required": ["items", "total", "page", "size"],
    "properties": {
        "items": {"type": "array", "items": TASK},
        "total": {"type": "integer", "minimum": 0},
        "page": {"type": "integer", "minimum": 1},
        "size": {"type": "integer", "minimum": 1},
    },
}

ERROR = {"type": "object", "required": ["detail"]}


def assert_schema(data, schema):
    errors = sorted(Draft202012Validator(schema).iter_errors(data), key=lambda e: list(e.path))
    assert not errors, "Schema violations:\n" + "\n".join(f"  {list(e.path)}: {e.message}" for e in errors)
