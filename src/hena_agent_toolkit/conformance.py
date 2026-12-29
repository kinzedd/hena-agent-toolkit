"""Independent, provider-neutral contract checks; no network or private integrations."""
from dataclasses import asdict, dataclass
from .provider import ProviderRequest, ProviderResult
from .manifest import validate_manifest

@dataclass(frozen=True)
class Check:
    name: str
    passed: bool
    detail: str = ""

def check_provider(provider):
    """Exercise the public synchronous provider contract with synthetic inputs."""
    checks = []
    for name, prompt, expected in (("nonempty_prompt", "synthetic test", True),
                                    ("empty_prompt", "", False)):
        try:
            result = provider.run(ProviderRequest(prompt=prompt, task_id="test"))
            valid = (isinstance(result, ProviderResult)
                     and type(result.ok) is bool
                     and isinstance(result.text, str)
                     and isinstance(result.error, str)
                     and isinstance(result.metadata, dict)
                     and result.ok is expected)
            checks.append(Check(name, valid, "" if valid else "contract mismatch"))
        except Exception as exc:
            checks.append(Check(name, False, type(exc).__name__))
    return checks

def report(checks):
    checks = list(checks)
    return {"passed": all(c.passed for c in checks), "checks": [asdict(c) for c in checks]}
