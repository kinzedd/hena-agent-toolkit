import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from hena_agent_toolkit.events import AgentEvent, EventLog

class ConcurrentEventTests(unittest.TestCase):
    def test_duplicate_threads(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            event = AgentEvent("same", "diagnostic", "synthetic")
            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(lambda _: EventLog(path).append(event), range(32)))
            self.assertEqual(sum(results), 1)
            self.assertEqual(list(EventLog(path).read()), [event])
