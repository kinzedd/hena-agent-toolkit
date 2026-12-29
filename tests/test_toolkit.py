import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from hena_agent_toolkit import (  # noqa: E402
    AgentEvent, CapabilityManifest, EventLog, MockProvider, ProviderRequest,
    TaskEnvelope, TaskState, can_transition, check_compatibility, redact_text,
    transition, validate_event, validate_manifest, validate_task,
)
from hena_agent_toolkit.cli import main as cli_main  # noqa: E402


class LifecycleTests(unittest.TestCase):
    def test_happy_path(self):
        state = transition(TaskState.QUEUED, TaskState.RUNNING)
        self.assertEqual(transition(state, TaskState.SUCCEEDED), TaskState.SUCCEEDED)

    def test_terminal_states_are_final(self):
        self.assertFalse(can_transition(TaskState.SUCCEEDED, TaskState.RUNNING))
        with self.assertRaises(ValueError):
            transition(TaskState.CANCELLED, TaskState.QUEUED)

    def test_failed_can_retry_via_queue(self):
        self.assertTrue(can_transition(TaskState.FAILED, TaskState.QUEUED))


class TaskTests(unittest.TestCase):
    def test_round_trip(self):
        task = TaskEnvelope.from_dict({"task_id": "t1", "title": "Demo", "state": "queued"})
        self.assertEqual(TaskEnvelope.from_dict(task.to_dict()), task)

    def test_validation_errors_are_specific(self):
        errors = validate_task({"state": "flying"})
        self.assertTrue(any("task_id" in e for e in errors))
        self.assertTrue(any("state must be one of" in e for e in errors))


class EventTests(unittest.TestCase):
    def test_log_dedupes_by_event_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = EventLog(Path(tmp) / "events.jsonl")
            event = AgentEvent(event_id="e1", type="task_created", summary="created")
            self.assertTrue(log.append(event))
            self.assertFalse(log.append(event))
            self.assertEqual([e.event_id for e in log.read()], ["e1"])
            self.assertEqual(list(log.read())[0].status, "UNKNOWN")

    def test_invalid_event_rejected(self):
        self.assertTrue(validate_event({"event_id": "e", "type": "nope", "summary": "x"}))
        self.assertTrue(validate_event({"event_id": "e", "type": "diagnostic",
                                        "summary": "x", "timestamp": "not-a-date"}))


class ManifestTests(unittest.TestCase):
    def test_compatibility(self):
        manifest = CapabilityManifest.from_dict(
            {"name": "demo", "version": "1.0.0", "capabilities": ["chat", "files"]})
        self.assertEqual(check_compatibility(manifest, ["chat"]), [])
        self.assertTrue(check_compatibility(manifest, ["browser"]))

    def test_duplicate_capabilities_invalid(self):
        self.assertTrue(validate_manifest(
            {"name": "d", "version": "1", "capabilities": ["a", "a"]}))

    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "manifest.json"
            path.write_text(json.dumps(
                {"name": "demo", "version": "1.0.0", "capabilities": ["chat"]}))
            self.assertEqual(cli_main([str(path), "--require", "chat"]), 0)
            self.assertEqual(cli_main([str(path), "--require", "browser"]), 1)
            self.assertEqual(cli_main([str(Path(tmp) / "missing.json")]), 2)


class ProviderAndRedactTests(unittest.TestCase):
    def test_mock_provider(self):
        provider = MockProvider(reply="hello")
        self.assertEqual(provider.run(ProviderRequest(prompt="hi")).text, "hello")
        self.assertFalse(provider.run(ProviderRequest(prompt=" ")).ok)

    def test_redaction(self):
        text = "api_key=abc123 Bearer abcdefghijklmnop sk-1234567890abcdefghij"
        redacted = redact_text(text)
        self.assertNotIn("abc123", redacted)
        self.assertNotIn("sk-1234", redacted)
        self.assertIn("[REDACTED]", redacted)


if __name__ == "__main__":
    unittest.main()
