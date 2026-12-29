---
name: principle-test-behavior-not-mocks
description: "Enforce the Two-Edit Bar: test observable behavior through public boundaries and reject mocked-SUT tests, spies, tautologies, and swallowed errors. Use only when the user types /principle-test-behavior-not-mocks."
disable-model-invocation: true
---

# Test Behavior, Not Mocks

Test observable behavior through real public boundaries—never mock choreography or private internals. Every test must clear the **Two-Edit Bar**: break observable behavior and the test goes red; refactor internals without changing behavior and it stays green.

- **Drive the real SUT:** Exercise the public API, CLI, or endpoint with real collaborators or lightweight fakes; mock only true external boundaries (network, clock, payment/email gateways).
- **Assert real outcomes:** Verify return values, state transitions, persisted records, and error contracts rather than `toHaveBeenCalledWith` call-order spies.
- **Reject on sight:** Mocked-SUT tests, private method patches, exact internal call-count assertions, tautologies (`mockOut == mockOut`), and swallowed errors (`catch {}`, `|| true`, silent skips).
- **Red flags:** Tests that pass when real serialization/validation breaks, or tests that must be rewritten after a behavior-preserving internal rename.
