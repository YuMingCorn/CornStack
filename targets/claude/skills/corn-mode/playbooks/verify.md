# Playbook: Code Verification (Checker + Test Slop Audit + Adversarial QA)

Use when verifying a branch, PR, feature, CLI, API, library, or test suite before calling it done.

## Steps

1. **Define target boundary.** Identify the real public surface (CLI binary, HTTP endpoint, library API, script, or git diff range) and the exact build/run command. If the test suite location is unclear, run `explore` (`flash`) to locate tests and entrypoints.
2. **Choose depth by risk:**
   - **Tier 1 — Standard check (small/scoped change):** dispatch a fresh `checker` (`inherit`) with `worker.md`, the brief, diff scope, and commands to run real tests and boundary probes.
   - **Tier 2 — Test-suite quality audit only:** read `../../test-slop-audit/SKILL.md` in full and run `audit_test_slop.py --strict` plus the Two-Edit Bar against the test directory.
   - **Tier 3 — Hostile release gate (default for `verify` / pre-release / untrusted AI code):** run both atomic skills in order:
     1. **Static Slop Audit:** read `../../test-slop-audit/SKILL.md` in full and run `uv run --no-project python -I "<test-slop-audit-dir>/scripts/audit_test_slop.py"` against the test directory, judging flagged tests by the Two-Edit Bar.
     2. **Black-Box Adversarial Assault (Zero-Trust Three-Layer Gate):** read `../../adversarial-qa/SKILL.md`, load `../../adversarial-qa/guardrails/zero-trust-constitution.md`, and execute `../../adversarial-qa/playbooks/zero-trust-e2e-gate.md`:
        - **E2E Baseline & Adversarial Wave:** dispatch fresh Breaker subagent(s) (read-only on production code, zero mocks) running `input-adversary`, `resilience-breaker`, and `boundary-defender` against `../../adversarial-qa/references/attack-matrix.md`, triggering `defect-forensics` immediately on any failure.
        - **Hell-Mode Round 2:** if Round 1 hits 0 `FAIL` and 0 `UNVERIFIED`, chain simultaneous failure modes on the 3 highest-risk boundaries.
        - **Final Gate:** issue binary `APPROVED` or `REJECTED` (`Strict Pass/Fail`, `Unverified = Fail`; any unaddressed critical slop violation also blocks `APPROVED`).
3. **Regression Defense Loop (only when asked to fix until clean):**
   - Hand the `REJECTED` `defect-forensics` report (and slop findings) to `builder` (`inherit`) with `worker.md` running `../../adversarial-qa/skills/defense-remediation.md` -> fix root causes and add zero-mock regression tests.
   - Dispatch a **fresh** Breaker / `checker` to re-run `test-slop-audit`, every failed MRE, plus Hell-Mode on touched boundaries.
   - Repeat until a fresh verifier returns `APPROVED` / `PASS`.

## Done when

A fresh read-only verifier returns a binary verdict (`APPROVED`/`PASS` or `REJECTED`/`FAIL`) backed by raw command output, exit codes, and zero unverified claims.
