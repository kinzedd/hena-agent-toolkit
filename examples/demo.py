"""End-to-end demo with safe, fictional data only. Run: python examples/demo.py"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hena_agent_toolkit import (  # noqa: E402
    AgentEvent, CapabilityManifest, EventLog, MockProvider, ProviderRequest,
    TaskEnvelope, TaskState, check_compatibility, transition, utc_now_iso,
)


def main() -> None:
    manifest = CapabilityManifest.from_dict(
        {"name": "demo-agent", "version": "0.1.0", "capabilities": ["chat"]})
    print("compatibility problems:", check_compatibility(manifest, ["chat"]))

    task = TaskEnvelope(task_id="demo-1", title="Say hello", correlation_id="demo-run")
    state = transition(task.state, TaskState.RUNNING)
    result = MockProvider(reply="Hello from the mock provider.").run(
        ProviderRequest(prompt="Say hello", task_id=task.task_id))
    state = transition(state, TaskState.SUCCEEDED if result.ok else TaskState.FAILED)
    print(f"task {task.task_id}: {state.value} - {result.text}")

    with tempfile.TemporaryDirectory() as tmp:
        log = EventLog(Path(tmp) / "events.jsonl")
        log.append(AgentEvent(event_id="demo-e1", type="task_state_changed",
                              summary=f"task {task.task_id} {state.value}",
                              timestamp=utc_now_iso(), task_id=task.task_id,
                              status=state.value))
        for event in log.read():
            print("event:", event.to_dict())


if __name__ == "__main__":
    main()
