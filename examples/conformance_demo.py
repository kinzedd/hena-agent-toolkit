"""Run synthetic contract checks without credentials or network access."""
import json
from hena_agent_toolkit.conformance import check_provider, report
from hena_agent_toolkit.provider import MockProvider
from hena_agent_toolkit.simulator import FaultProvider

if __name__ == "__main__":
    for provider in (MockProvider(), FaultProvider("timeout"), FaultProvider("malformed")):
        print(json.dumps(report(check_provider(provider)), indent=2))
