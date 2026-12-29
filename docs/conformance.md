# Provider conformance and fault simulation

Run from an installed checkout:

    python examples/conformance_demo.py
    python -m unittest discover -s tests -v

The suite exercises the synchronous public provider interface using synthetic
inputs. It checks response types and the expected success/failure behavior for
nonempty and empty prompts. FaultProvider simulates exceptions, failed calls
and malformed responses without network access.

This is a narrow contract smoke test, not a certification of security,
production reliability, or compatibility with any specific commercial provider.
Only run checks against providers explicitly configured for testing.

The implementation is independent of the proprietary HENA Hub application.
