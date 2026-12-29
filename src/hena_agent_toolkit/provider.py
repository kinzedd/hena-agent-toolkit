"""Provider-neutral interface definition plus a deterministic mock.

This module defines the shape of a provider call. It intentionally contains
no provider selection, routing, fallback, or account-handling logic: those
are product decisions each integrator makes for themselves.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable


@dataclass(frozen=True)
class ProviderRequest:
    prompt: str
    task_id: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ProviderResult:
    ok: bool
    text: str = ""
    error: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@runtime_checkable
class AgentProvider(Protocol):
    name: str

    def run(self, request: ProviderRequest) -> ProviderResult:
        ...


class MockProvider:
    """Deterministic provider for tests and examples. Never calls a network."""

    name = "mock"

    def __init__(self, reply: str = "mock reply"):
        self.reply = reply
        self.requests: list[ProviderRequest] = []

    def run(self, request: ProviderRequest) -> ProviderResult:
        self.requests.append(request)
        if not request.prompt.strip():
            return ProviderResult(ok=False, error="empty prompt")
        return ProviderResult(ok=True, text=self.reply, metadata={"provider": self.name})
