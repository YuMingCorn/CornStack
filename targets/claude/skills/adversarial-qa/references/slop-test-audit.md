# AI Test-Slop Audit Guide

AI-generated test suites frequently inflate pass counts while proving nothing. Use this guide alongside `scripts/audit_test_slop.py` to strip fake coverage and enforce behavior-driven verification.

---

## The Two-Edit Bar (Binary Test Quality Rule)

Evaluate every test against two imagined code changes:
1. **Break the observable behavior** (wrong return value, dropped side effect, broken error handling, lost persistence). If the test still passes, it is **slop**. Delete or rewrite it.
2. **Refactor the internals** while keeping every observable output, state change, and external call identical. If the test breaks, it is **implementation-coupled slop**. Rewrite against the public boundary.

---

## Slop Taxonomy (Reject On Sight)

| Slop Pattern | Why It Lies | Required Replacement |
| --- | --- | --- |
| **Mocking the system under test** (`patch`, `MagicMock`, `jest.mock`, `monkeypatch` replacing core collaborators in E2E or integration tests) | Tests the mock's script, not the software. Real bugs at serialization, locking, I/O, and wiring boundaries slip through. | Run the real component against a real temp dir, real local socket/server, or real subprocess. |
| **Implementation spies** (`assert_called_once_with` on internal/private helpers) | Locks in call order and private names while never verifying actual state or output. | Assert observable state on disk, return value, exit code, or wire payload received by an external boundary. |
| **Tautological assertions** (`assert True`, `assert result is not None`, `assert fn(x) == fn(x)`, asserting mock return values) | Always green even when behavior is completely broken. | Derive concrete expected values independently from the requirement or spec. |
| **Error swallowing** (`try: ... except Exception: pass`, bare `pytest.skip` on failure) | Hides crashes as green or skipped tests. | Let unexpected errors fail loudly; assert specific expected error types and exit codes. |
| **Happy-path-only monoculture** | Proves the code works when nobody misuses it; misses every production crash. | Pair every happy-path test with malformed, boundary, concurrent, and crash-recovery probes. |
| **Inverted coverage waste** (hundreds of brittle mocked unit tests, handful of E2E tests) | High maintenance cost, low defect-detection rate. | Keep unit tests strictly for pure algorithms, state-machine invariants, and parsers. Invest primary test budget in zero-mock end-to-end tests. |

---

## Scanner Thresholds (`scripts/audit_test_slop.py`)

When running in `--strict` mode, the scanner fails if any of these structural violations occur:
- **Zero-mock E2E breach:** any mock/patch/stub import or call inside `--e2e-dir`.
- **Assertion-less test:** any test function with zero assertions (and no `pytest.raises` / `expect` / `assert` / error-check).
- **Tautology or swallowed exception:** `assert True`, `except ...: pass`, or unconditional `pytest.skip` inside test bodies.
- **Excessive mock density:** mock/patch calls exceeding `--max-mock-ratio` (default `0.5` per test function) across non-E2E tests.
- **Implementation spy abuse:** `assert_called*` / `toHaveBeenCalled*` assertions exceeding `--max-spies` (default `0` in `--e2e-dir`, warn above threshold elsewhere).

Treat every scanner failure as a real gate block until the slop test is rewritten against observable behavior or deleted.
