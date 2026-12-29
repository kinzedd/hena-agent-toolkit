"""Generic task envelope: the smallest contract two agent tools need to agree on."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from .lifecycle import TaskState

REQUIRED_FIELDS = ("task_id", "title", "state")


@dataclass(frozen=True)
class TaskEnvelope:
    task_id: str
    title: str
    state: TaskState = TaskState.QUEUED
    correlation_id: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["state"] = self.state.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TaskEnvelope":
        errors = validate_task(data)
        if errors:
            raise ValueError("; ".join(errors))
        return cls(
            task_id=data["task_id"],
            title=data["title"],
            state=TaskState(data.get("state", "queued")),
            correlation_id=data.get("correlation_id", ""),
            metadata=dict(data.get("metadata") or {}),
        )


def validate_task(data: Any) -> list[str]:
    """Return human-readable validation errors (empty list means valid)."""
    if not isinstance(data, dict):
        return ["task must be a JSON object"]
    errors: list[str] = []
    for name in REQUIRED_FIELDS:
        if name not in data:
            errors.append(f"missing required field: {name}")
    for name in ("task_id", "title"):
        if name in data and (not isinstance(data[name], str) or not data[name].strip()):
            errors.append(f"{name} must be a non-empty string")
    if "state" in data:
        try:
            TaskState(data["state"])
        except (ValueError, TypeError):
            allowed = ", ".join(s.value for s in TaskState)
            errors.append(f"state must be one of: {allowed}")
    if "correlation_id" in data and not isinstance(data["correlation_id"], str):
        errors.append("correlation_id must be a string")
    if "metadata" in data and not isinstance(data["metadata"], dict):
        errors.append("metadata must be an object")
    return errors
