# Playbook: Code Verification (Checker + Test Slop Audit + Adversarial QA)

Use when verifying a branch, PR, feature, CLI, API, library, or test suite before calling it done.

## Steps

1. **Define target boundary.** Identify the real public surface (CLI binary, HTTP endpoint, library API, script, or git diff range) and exact build/run command. Dispatch `explore` (`flash`) if test paths or entrypoints are unclear.
2. **Choose depth by risk:**
   - **Tier 1 — Standard check (small/scoped change):** dispatch a fresh `checker` (`inherit`) with `worker.md`, the brief, diff scope, and commands to run real tests and boundary probes.
   - **Tier 2 — Test-suite quality audit only:** follow `../../test-slop-audit/SKILL.md` in full.
   - **Tier 3 — Hostile release gate (default for `verify` / pre-release / untrusted AI code):** run both skills in order:
     1. `../../test-slop-audit/SKILL.md` (any unaddressed critical slop violation blocks `APPROVED`).
     2. `../../adversarial-qa/SKILL.md` with fresh read-only Breaker subagent(s) (`worker.md`).
3. **Fix loop (only when asked to fix until clean):**
   - Pass `REJECTED` forensics and slop findings to `builder` (`inherit`) with `worker.md` running `../../adversarial-qa/references/probes/defense-remediation.md`.
   - Dispatch a **fresh** Breaker / `checker` to re-run `../../test-slop-audit/SKILL.md` and `../../adversarial-qa/SKILL.md` on touched boundaries until `APPROVED` / `PASS`.

## Done when

A fresh read-only verifier returns a binary verdict (`APPROVED`/`PASS` or `REJECTED`/`FAIL`) backed by raw command output, exit codes, and zero unverified claims.
