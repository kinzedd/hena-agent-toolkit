import unittest
from hena_agent_toolkit.conformance import check_provider, report
from hena_agent_toolkit.provider import MockProvider
from hena_agent_toolkit.simulator import FaultProvider

class ConformanceTests(unittest.TestCase):
    def test_mock(self):
        self.assertTrue(report(check_provider(MockProvider()))["passed"])

    def test_faults(self):
        for scenario in ("timeout", "failure", "malformed"):
            with self.subTest(scenario=scenario):
                self.assertFalse(report(check_provider(FaultProvider(scenario)))["passed"])

    def test_success(self):
        self.assertTrue(report(check_provider(FaultProvider("success")))["passed"])

    def test_unknown(self):
        with self.assertRaises(ValueError):
            FaultProvider("unknown")
