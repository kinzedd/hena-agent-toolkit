"""Capability manifest validation and compatibility checking.

A manifest is a small JSON document an agent tool publishes to say what it
can do. A host checks a manifest against its requirements before wiring the
tool in, instead of discovering mismatches at runtime.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

SUPPORTED_SCHEMA_VERSIONS = frozenset({1})


@dataclass(frozen=True)
class CapabilityManifest:
    name: str
    version: str
    schema_version: int = 1
    capabilities: tuple[str, ...] = ()
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CapabilityManifest":
        errors = validate_manifest(data)
        if errors:
            raise ValueError("; ".join(errors))
        return cls(
            name=data["name"],
            version=data["version"],
            schema_version=data.get("schema_version", 1),
            capabilities=tuple(data.get("capabilities") or ()),
            metadata=dict(data.get("metadata") or {}),
        )


def validate_manifest(data: Any) -> list[str]:
    if not isinstance(data, dict):
        return ["manifest must be a JSON object"]
    errors: list[str] = []
    for name in ("name", "version"):
        if not isinstance(data.get(name), str) or not data[name].strip():
            errors.append(f"{name} must be a non-empty string")
    schema = data.get("schema_version", 1)
    if not isinstance(schema, int) or isinstance(schema, bool):
        errors.append("schema_version must be an integer")
    caps = data.get("capabilities", [])
    if not isinstance(caps, list) or not all(isinstance(c, str) and c for c in caps):
        errors.append("capabilities must be a list of non-empty strings")
    elif len(set(caps)) != len(caps):
        errors.append("capabilities must not contain duplicates")
    if "metadata" in data and not isinstance(data["metadata"], dict):
        errors.append("metadata must be an object")
    return errors


def check_compatibility(manifest: CapabilityManifest, required_capabilities: Any = ()) -> list[str]:
    """Return incompatibilities (empty list means compatible)."""
    problems: list[str] = []
    if manifest.schema_version not in SUPPORTED_SCHEMA_VERSIONS:
        problems.append(f"unsupported schema_version: {manifest.schema_version}")
    missing = sorted(set(required_capabilities) - set(manifest.capabilities))
    if missing:
        problems.append(f"missing required capabilities: {', '.join(missing)}")
    return problems
