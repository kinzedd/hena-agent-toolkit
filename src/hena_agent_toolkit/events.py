"""Append-only JSONL agent event log with validation and de-duplication.

Unknown values are represented explicitly (the string "UNKNOWN") rather than
invented, so a consumer can always tell "no data" from a real zero.
"""
from __future__ import annotations

import json
import os
import tempfile
import threading
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Iterator

_WRITE_LOCK = threading.RLock()

UNKNOWN = "UNKNOWN"
EVENT_TYPES = frozenset({"task_created", "task_state_changed", "provider_result", "diagnostic"})


@dataclass(frozen=True)
class AgentEvent:
    event_id: str
    type: str
    summary: str
    timestamp: str = ""
    task_id: str = ""
    correlation_id: str = ""
    status: str = UNKNOWN

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AgentEvent":
        errors = validate_event(data)
        if errors:
            raise ValueError("; ".join(errors))
        return cls(**{k: data.get(k, "") for k in
                      ("event_id", "type", "summary", "timestamp", "task_id", "correlation_id")},
                   status=data.get("status", UNKNOWN))


def validate_event(data: Any) -> list[str]:
    if not isinstance(data, dict):
        return ["event must be a JSON object"]
    errors: list[str] = []
    for name in ("event_id", "type", "summary"):
        if not isinstance(data.get(name), str) or not data[name].strip():
            errors.append(f"{name} must be a non-empty string")
    if isinstance(data.get("type"), str) and data["type"] not in EVENT_TYPES:
        errors.append(f"type must be one of: {', '.join(sorted(EVENT_TYPES))}")
    ts = data.get("timestamp", "")
    if ts:
        try:
            datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        except ValueError:
            errors.append("timestamp must be ISO-8601")
    return errors


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class EventLog:
    """A JSONL file where each line is one self-contained event."""

    def __init__(self, path: str | Path):
        self.path = Path(path)

    def append(self, event: AgentEvent) -> bool:
        """Append unless the event_id is already present. Returns True if written."""
        errors = validate_event(event.to_dict())
        if errors:
            raise ValueError("; ".join(errors))
        with _WRITE_LOCK:
            if event.event_id in {e.event_id for e in self.read()}:
                return False
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(event.to_dict(), ensure_ascii=False) + "\n")
            return True

    def read(self) -> Iterator[AgentEvent]:
        if not self.path.exists():
            return
        with self.path.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    yield AgentEvent.from_dict(json.loads(line))

    def write_snapshot(self, events: Iterable[AgentEvent]) -> None:
        """Atomically replace the log (temp file + rename) so readers never see a partial write."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(self.path.parent), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                for event in events:
                    fh.write(json.dumps(event.to_dict(), ensure_ascii=False) + "\n")
            os.replace(tmp, self.path)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise
