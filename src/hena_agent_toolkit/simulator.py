"""Deterministic synthetic failures for testing integration boundaries."""
from .provider import ProviderResult

class FaultProvider:
    name = "fault-simulator"

    def __init__(self, scenario):
        if scenario not in {"timeout", "failure", "malformed", "success"}:
            raise ValueError("unknown scenario")
        self.scenario = scenario

    def run(self, request):
        if self.scenario == "timeout":
            raise TimeoutError("synthetic timeout")
        if self.scenario == "failure":
            return ProviderResult(ok=False, error="synthetic failure")
        if self.scenario == "malformed":
            return {"unexpected": True}
        return ProviderResult(ok=bool(request.prompt.strip()), text="synthetic response")
