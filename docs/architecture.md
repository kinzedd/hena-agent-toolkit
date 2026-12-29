# Architecture

The toolkit is six small modules with one-way dependencies:

- `lifecycle` — task states and legal transitions. No dependencies.
- `tasks` — the task envelope contract; depends on `lifecycle` for states.
- `events` — validated JSONL event log; independent.
- `manifest` — capability manifest validation and compatibility; independent.
- `provider` — provider call interface and mock; independent.
- `redact` — log scrubbing; independent.
- `cli` — `hena-agent-check`, a thin wrapper over `manifest`.

Principles:

1. **Contracts, not policy.** The toolkit says what a task/event/manifest
   looks like and which transitions are legal. It never decides which
   provider runs a task, in what order, or with what account.
2. **Explicit unknowns.** Missing data is `"UNKNOWN"`, never a guessed
   number, so dashboards and consumers cannot mistake absence for zero.
3. **Append-only events, atomic snapshots.** Event lines are self-contained;
   snapshot replacement is temp-file-plus-rename so a reader polling the
   file never sees a half-written state.
4. **Validation with specific errors.** Every validator returns a list of
   human-readable problems instead of raising on the first one, so a host
   can show an integrator everything that is wrong at once.
