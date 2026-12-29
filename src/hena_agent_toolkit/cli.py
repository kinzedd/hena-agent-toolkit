"""Command-line compatibility checker: validate a manifest file before integrating a tool."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .manifest import CapabilityManifest, check_compatibility, validate_manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hena-agent-check",
                                     description="Validate an agent capability manifest.")
    parser.add_argument("manifest", help="Path to a manifest JSON file")
    parser.add_argument("--require", action="append", default=[],
                        help="Required capability (repeatable)")
    args = parser.parse_args(argv)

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
