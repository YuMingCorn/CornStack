# Playbook: Code Verification (Adversarial QA + Checker)

Use when verifying a branch, PR, feature, CLI, API, library, or test suite before calling it done.

## Steps

1. **Define target boundary.** Identify the real public surface (CLI binary, HTTP endpoint, library API, script, or git diff range) and the exact build/run command. If the test suite location is unclear, run `explore` (`flash`) to locate tests and entrypoints.
2. **Choose depth by risk:**
   - **Standard check (small/scoped change):** dispatch a fresh `checker` (`inherit`) with `worker.md`, the brief, diff scope, and commands to run real tests and boundary probes.
   - **Hostile release gate (default for `verify` / pre-release / untrusted AI code):** read `../../adversarial-qa/SKILL.md` in full and execute all 4 gates:
     - **Gate 1 (Slop Audit):** run `uv run --no-project python -I "<adversarial-qa-dir>/scripts/audit_test_slop.py"` against the test directory and judge flagged tests by the two-edit bar.
     - **Gate 2 (6-Class Black-Box Assault):** dispatch fresh Breaker subagent(s) (read-only on production code, zero mocks) covering all 6 classes in `../../adversarial-qa/references/attack-matrix.md`.
     - **Gate 3 (Hell-Mode Round 2):** if Gate 2 hits 0 `FAIL`, chain simultaneous failure modes on the 3 highest-risk boundaries.
     - **Gate 4 (Binary Verdict):** issue `APPROVED` or `REJECTED` with verbatim evidence.
3. **Fix loop (only when asked to fix until clean):**
   - Hand the `REJECTED` MRE report to `builder` (`inherit`) with `worker.md` -> fix root causes and add zero-mock regression tests.
   - Dispatch a **fresh** Breaker / `checker` to re-run every failed MRE plus Hell-Mode on touched boundaries.
   - Repeat until a fresh verifier returns `APPROVED` / `PASS`.

## Done when

A fresh read-only verifier returns a binary verdict (`APPROVED`/`PASS` or `REJECTED`/`FAIL`) backed by raw command output, exit codes, and zero unverified claims.
