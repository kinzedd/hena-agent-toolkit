"""Command-line compatibility checker: validate a manifest file before integrating a tool."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .manifest import CapabilityManifest, check_compatibility, validate_manifest


def main(argv: list[str] | None = None) -> int:
    args_list = list(sys.argv[1:] if argv is None else argv)
    if args_list and args_list[0] in {"test", "simulate", "replay"}:
        command = args_list.pop(0)
        sub = argparse.ArgumentParser(prog=f"hena-agent-check {command}")
        if command == "replay":
            sub.add_argument("log")
            opts = sub.parse_args(args_list)
            from .events import EventLog
            from .replay import replay
            try:
                states = replay(EventLog(opts.log).read())
            except (ValueError, OSError) as exc:
                print(f"invalid log: {exc}", file=sys.stderr)
                return 1
            print(json.dumps({k: v.value for k, v in states.items()}, sort_keys=True))
            return 0
        from .conformance import check_provider, report
        from .provider import MockProvider
        from .simulator import FaultProvider
        if command == "simulate":
            sub.add_argument("--scenario", required=True,
                             choices=["timeout", "failure", "malformed", "success"])
        opts = sub.parse_args(args_list)
        provider = MockProvider() if command == "test" else FaultProvider(opts.scenario)
        result = report(check_provider(provider))
        print(json.dumps(result, indent=2))
        return 0 if result["passed"] else 1
    if args_list and args_list[0] == "validate":
        args_list.pop(0)
    parser = argparse.ArgumentParser(prog="hena-agent-check",
                                     description="Validate an agent capability manifest.")
    parser.add_argument("manifest", help="Path to a manifest JSON file")
    parser.add_argument("--require", action="append", default=[],
                        help="Required capability (repeatable)")
    args = parser.parse_args(args_list)

    try:
        data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: cannot read manifest: {exc}", file=sys.stderr)
        return 2

    errors = validate_manifest(data)
    if errors:
        for error in errors:
            print(f"invalid: {error}", file=sys.stderr)
        return 1

    manifest = CapabilityManifest.from_dict(data)
    problems = check_compatibility(manifest, args.require)
    if problems:
        for problem in problems:
            print(f"incompatible: {problem}", file=sys.stderr)
        return 1

    print(f"ok: {manifest.name} {manifest.version} "
          f"(capabilities: {', '.join(manifest.capabilities) or 'none'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
