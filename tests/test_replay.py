import unittest
from hena_agent_toolkit.events import AgentEvent
from hena_agent_toolkit.replay import replay
from hena_agent_toolkit.lifecycle import TaskState

class ReplayTests(unittest.TestCase):
    def test_replay(self):
        events = [AgentEvent("1", "task_created", "created", task_id="a"),
                  AgentEvent("2", "task_state_changed", "started", task_id="a", status="running"),
                  AgentEvent("3", "task_state_changed", "done", task_id="a", status="succeeded")]
        self.assertEqual(replay(events), {"a": TaskState.SUCCEEDED})
        with self.assertRaises(ValueError):
            replay(events + events[:1])
        with self.assertRaises(ValueError):
            replay(events[1:])
    def test_illegal_transition(self):
        with self.assertRaises(ValueError):
            replay([AgentEvent("1", "task_created", "created", task_id="a"),
                    AgentEvent("2", "task_state_changed", "done", task_id="a", status="succeeded")])
