"""Best-effort secret redaction for diagnostic logs.

This is a safety net for log output, not a security boundary: never put real
credentials in logs in the first place.
"""
from __future__ import annotations

import re

_PATTERNS = [
    re.compile(r"(?i)\b(api[_-]?key|access[_-]?token|auth[_-]?token|password|secret)\b(\s*[:=]\s*)\S+"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._-]{16,}", re.IGNORECASE),
]


def redact_text(text: str) -> str:
    result = text
    result = _PATTERNS[0].sub(lambda m: f"{m.group(1)}{m.group(2)}[REDACTED]", result)
    for pattern in _PATTERNS[1:]:
        result = pattern.sub("[REDACTED]", result)
    return result
