"""HENA Agent Toolkit: small, provider-neutral building blocks for agent integrations."""

from .events import AgentEvent, EventLog, utc_now_iso, validate_event
from .lifecycle import TaskState, can_transition, transition
from .manifest import CapabilityManifest, check_compatibility, validate_manifest
from .provider import AgentProvider, MockProvider, ProviderRequest, ProviderResult
from .redact import redact_text
from .tasks import TaskEnvelope, validate_task

__all__ = [
    "AgentEvent", "EventLog", "utc_now_iso", "validate_event",
    "TaskState", "can_transition", "transition",
    "CapabilityManifest", "check_compatibility", "validate_manifest",
    "AgentProvider", "MockProvider", "ProviderRequest", "ProviderResult",
    "redact_text", "TaskEnvelope", "validate_task",
]
__version__ = "0.1.0"
