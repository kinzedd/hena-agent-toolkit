# HENA Agent Toolkit

Small, provider-neutral building blocks for integrating AI agents, extracted
as a selective open-source release from **HENA Hub** — a local-first pixel
agent environment ("let agent live with you") in active development since
11 December 2026. The broader HENA Hub application remains proprietary; this
repository contains only the reusable, non-differentiating components listed
below, and the MIT license applies only to the contents of this repository.

## The problem

Every agent integration re-invents the same plumbing: a task shape both
sides agree on, a lifecycle that cannot jump from "cancelled" back to
"running", an event log consumers can tail safely, and a way to check —
before wiring a tool in — whether it actually supports what the host needs.
This toolkit is that plumbing, with no provider, account, or network code.

## What's included

- **Task envelope** (`tasks.py`) — a validated JSON task contract with
  correlation IDs and free-form metadata.
- **Task lifecycle** (`lifecycle.py`) — explicit state machine
  (`queued → running → succeeded/failed/blocked/cancelled`) with illegal
  transitions rejected instead of silently accepted.
- **Event log** (`events.py`) — append-only JSONL events with validation,
  de-duplication by event ID, atomic snapshot replacement, and an explicit
  `"UNKNOWN"` value instead of invented data.
- **Capability manifests** (`manifest.py`, `cli.py`) — a tool publishes what
  it can do; a host validates the manifest and checks required capabilities
  before integrating it.
- **Provider interface** (`provider.py`) — the shape of a provider call,
  plus a deterministic `MockProvider` for tests. No routing, fallback, or
  account handling: those are each integrator's own product decisions.
- **Log redaction** (`redact.py`) — best-effort secret scrubbing for
  diagnostic output.

Standard library only. Python 3.10+.

## Quick start

```sh
pip install .
python examples/demo.py
hena-agent-check examples/manifest.json --require chat
python -m unittest discover -s tests -v
```

```python
from hena_agent_toolkit import (
    CapabilityManifest, MockProvider, ProviderRequest,
    TaskEnvelope, TaskState, check_compatibility, transition,
)

manifest = CapabilityManifest.from_dict(
    {"name": "demo-agent", "version": "0.1.0", "capabilities": ["chat"]})
assert check_compatibility(manifest, ["chat"]) == []

task = TaskEnvelope(task_id="demo-1", title="Say hello")
state = transition(task.state, TaskState.RUNNING)
result = MockProvider().run(ProviderRequest(prompt="Say hello", task_id=task.task_id))
state = transition(state, TaskState.SUCCEEDED if result.ok else TaskState.FAILED)
```

## Conformance and reliability tools

- Run `python examples/conformance_demo.py` for synthetic provider contract checks.
- Use `hena_agent_toolkit.simulator.FaultProvider` to simulate failures.
- Use `hena_agent_toolkit.replay.replay` to verify task lifecycle event sequences.
- See `schemas/` for language-independent JSON contracts.
- Run `python examples/benchmark.py --count 1000` for local event throughput.
- Event appends are serialized within one Python process; cross-process writes
  and concurrent snapshot replacement require external coordination.

```sh
hena-agent-check test
hena-agent-check simulate --scenario timeout
hena-agent-check replay events.jsonl
```

The timeout example intentionally exits nonzero to demonstrate a failed check.

See [conformance documentation](docs/conformance.md).

## Scope and honesty notes

- This is a **selective extraction**, first published 30 December 2026. The
  parent project began 11 December 2026; this repository's Git history starts
  at public extraction, because the private history contains proprietary
  application code that is not part of this release. See `CHANGELOG.md`.
- Development is AI-assisted and owner-directed; that workflow is described
  in `CONTRIBUTING.md` rather than hidden.
- Visibility note: this repository is initially public for a
  seven-calendar-day evaluation period from 30 December 2026, after which
  the owner will review visibility and any program obligations before
  committing to longer-term public maintenance. The MIT grant for copies
  obtained while public is not revoked by any later visibility change.
- Not included, by design: the HENA Hub application, its orchestration and
  provider-integration implementations, artwork and characters, and any
  unreleased features. Nothing here depends on private code.

## License

MIT — see `LICENSE`. The grant covers this repository's contents only.
