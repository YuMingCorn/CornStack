---
name: test-slop-audit
description: "Statically audit a test suite for AI mock-slop, implementation spies, tautological assertions, and swallowed errors using audit_test_slop.py and the Two-Edit Bar. Use only when the user types /test-slop-audit."
argument-hint: "[optional tests path or leave blank to auto-detect]"
disable-model-invocation: true
---

# Test Slop Audit (Kill Fake Green Suites)

Audit an existing test suite before trusting its green checkmarks. Expose mocked-SUT tests, private-helper spies, tautologies, and swallowed errors using deterministic static scanning plus the **Two-Edit Bar**.

Read-only by default: report violations and concrete rewrite targets; edit or delete tests only when the user asks to fix them. If the user passes no path, auto-detect the repository's test directories (e.g., `tests/`, `test/`, `__tests__/`) instead of requiring CLI arguments.

---

## Workflow

### 1. Run the Structural Scanner

Run the bundled static auditor against the repo's test directory:

```bash
uv run --no-project python -I "<skill-dir>/scripts/audit_test_slop.py" <tests-dir> --e2e-dir <e2e-dir> --strict
```

Where `<skill-dir>` is the folder containing this `SKILL.md`. Omit `--e2e-dir` if no dedicated E2E directory exists.

**Done when:** scanner stdout, stderr, and exit code are captured verbatim.

### 2. Judge Flagged Tests by the Two-Edit Bar

Read [`references/slop-test-audit.md`](references/slop-test-audit.md) in full when violations are flagged or when reviewing/rewriting tests. Evaluate every flagged test against two imagined changes:

1. **Break observable behavior** (wrong return value, dropped side effect, broken error handling, lost persistence) -> test must go **red**.
2. **Refactor internals** while preserving observable behavior -> test must stay **green**.

Reject any test that mocks the system under test, spies on private helpers (`assert_called*`, `toHaveBeenCalled*`), asserts tautologies (`assert True`, `assert x == x`), or swallows errors (`except Exception: pass`).

**Done when:** every flagged violation is classified as `REJECTED (SLOP)` or `LEGITIMATE` with `path:line` evidence and a concrete behavior-driven replacement.

### 3. Deliver Verdict & Rewrite Plan

Return:
- **Verdict**: `CLEAN` (0 blocking violations, >= 1 test scanned), `SLOP DETECTED` (blocking violations or mock-ratio breach), or `UNVERIFIED` (0 tests found — exit code `2` under `--strict`)
- **Raw scanner output** and exit code (including any partial-coverage Go/Rust warnings)
- **Findings table** (`path:line`, slop class, why it lies, required zero-mock replacement)

For full runtime verification after the suite is clean, follow up with live black-box end-to-end verification against the real built artifact.
