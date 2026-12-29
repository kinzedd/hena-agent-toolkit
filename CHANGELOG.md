# Changelog

## Unreleased 0.2.0

- Provider contract smoke tests and deterministic fault simulation.
- JSON schemas for task and capability contracts.
- Strict lifecycle event replay, in-process append locking and metadata validation.
- CLI commands, synthetic examples, benchmark harness and regression tests.

## Public history

- **2026-12-30** — First public release (0.1.0): selective extraction of
  generic agent-integration components (task envelope, lifecycle, event log,
  capability manifests + compatibility CLI, provider interface + mock, log
  redaction), with tests, examples, and CI.

## Parent project history (context, not this repository's Git history)

HENA Hub was initiated on 2026-12-11 and has been in continuous, owner-led,
AI-assisted development since: product kickoff and architecture (Dec 11–12),
single-agent foundation and packaging iterations (Dec 12–17), life-engine
and provider-integration batches (Dec 17–24), and integration, remediation,
and independent playtest rounds (Dec 24–29). Those milestones are recorded
in the private project's development logs. No private commits were imported
into this repository: filtering the full history would risk exposing
proprietary application code, so the public history honestly starts at
extraction. Original development dates and public release dates are kept
distinct throughout this repository.
