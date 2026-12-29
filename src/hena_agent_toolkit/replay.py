"""Strict, deterministic replay of public task lifecycle events."""
from .lifecycle import TaskState, transition

def replay(events):
    states = {}
    seen = set()
    for event in events:
        if event.event_id in seen:
            raise ValueError("duplicate event ID")
        seen.add(event.event_id)
        if event.type == "task_created":
            if not event.task_id or event.task_id in states:
                raise ValueError("missing or duplicate task ID")
            states[event.task_id] = TaskState.QUEUED
        elif event.type == "task_state_changed":
            if event.task_id not in states:
                raise ValueError("unknown task ID")
            states[event.task_id] = transition(states[event.task_id], TaskState(event.status))
    return states
