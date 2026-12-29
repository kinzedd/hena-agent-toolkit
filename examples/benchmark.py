"""Reproducible local benchmark; results depend on hardware."""
import argparse
import tempfile
import time
from pathlib import Path
from hena_agent_toolkit.events import AgentEvent, EventLog

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=1000)
    args = parser.parse_args()
    if args.count < 1:
        parser.error("count must be positive")
    with tempfile.TemporaryDirectory() as directory:
        log = EventLog(Path(directory) / "events.jsonl")
        start = time.perf_counter()
        for i in range(args.count):
            log.append(AgentEvent(str(i), "diagnostic", "synthetic"))
        elapsed = time.perf_counter() - start
        assert sum(1 for _ in log.read()) == args.count
        print(f"{args.count} events in {elapsed:.3f}s; {args.count / elapsed:.1f} events/s")

if __name__ == "__main__":
    main()
