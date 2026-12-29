import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from hena_agent_toolkit.cli import main

class ConformanceCLITests(unittest.TestCase):
    def test_commands(self):
        for args, expected in [(["test"], 0), (["simulate", "--scenario", "timeout"], 1)]:
            with self.subTest(args=args), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(args), expected)
                self.assertEqual(json.loads(out.getvalue())["passed"], expected == 0)

    def test_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            path.write_text('{"event_id":"1","type":"task_created","summary":"created","task_id":"a"}\n', encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(["replay", str(path)]), 0)
                self.assertEqual(json.loads(out.getvalue()), {"a": "queued"})
