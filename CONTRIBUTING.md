# Contributing

Issues and pull requests are welcome. Please keep changes small, add or
update tests, and run:

```sh
python -m unittest discover -s tests -v
python examples/demo.py
```

Design rules for this toolkit:

- Standard library only; no network calls, no credentials, no telemetry.
- Generic contracts only. Provider-specific behaviour, routing policy, and
  product logic belong in the integrator's own code, not here.
- Unknown data is represented explicitly (`"UNKNOWN"`), never invented.
- Validation errors should say exactly what is wrong and what is allowed.

Development process: this project is owner-directed and AI-assisted. The
owner sets product direction, reviews and tests changes, and makes final
decisions; AI tools help implement, review, and document. Contributions are
reviewed on the same terms regardless of how they were produced.
