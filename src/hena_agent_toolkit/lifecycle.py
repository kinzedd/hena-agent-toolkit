"""Generic task lifecycle. Deliberately boring: no scheduling or routing policy."""
from __future__ import annotations

from enum import Enum


class TaskState(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    BLOCKED = "blocked"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"


TERMINAL_STATES = frozenset({TaskState.SUCCEEDED, TaskState.FAILED, TaskState.CANCELLED})

_ALLOWED: dict[TaskState, frozenset[TaskState]] = {
    TaskState.QUEUED: frozenset({TaskState.RUNNING, TaskState.BLOCKED, TaskState.CANCELLED}),
    TaskState.RUNNING: frozenset({TaskState.BLOCKED, TaskState.SUCCEEDED, TaskState.FAILED, TaskState.CANCELLED}),
    TaskState.BLOCKED: frozenset({TaskState.QUEUED, TaskState.CANCELLED}),
    TaskState.SUCCEEDED: frozenset(),
    TaskState.FAILED: frozenset({TaskState.QUEUED}),  # explicit retry re-queues
    TaskState.CANCELLED: frozenset(),
}


def can_transition(current: TaskState, nxt: TaskState) -> bool:
    return nxt in _ALLOWED[TaskState(current)]


def transition(current: TaskState, nxt: TaskState) -> TaskState:
    current, nxt = TaskState(current), TaskState(nxt)
    if not can_transition(current, nxt):
        raise ValueError(f"illegal task transition: {current.value} -> {nxt.value}")
    return nxt
