# Playbook: Bugfix (Repro -> Root Cause -> Defect Guard -> Revert Proof)

Use when diagnosing and fixing a bug, crash, or regression, or hardening an existing fix with a permanent **Defect Guard**.

- **Modes:** default (live bug: repro -> root cause -> fix -> guard -> revert proof), `--guard-only` (fix already applied: verify root cause & siblings -> add guard -> revert proof), `--from-history [range]` (mine recent commits, default last 10, for unguarded bugfixes -> confirm targets with user -> add guard -> revert proof).

## Steps

1. **Locate and isolate root cause.** Dispatch `corn-search` (`inherit`) to trace the symptom back to the first place state goes wrong (`path:line`). State the concrete hypothesis before editing anything. If two fixes sharing the same assumption fail, apply `../../principle-first-principles/SKILL.md` to strip conventions and attack the premise before patching again.
2. **Build a failing reproduction (`red`).** For a live bug, create a minimal zero-mock reproducer (test or executable probe) that fails on the current code and proves the exact user-visible defect; capture raw failing output. (In `--guard-only` or `--from-history`, inspect the applied fix diff and isolate the primary **behavioral fix hunk** from shared types, imports, or guard code.)
3. **Audit siblings and fix root cause.** Search the repository for other occurrences of the same root-cause anti-pattern (`corn-search` or `corn-audit`) and dispatch `corn-builder` (`inherit`) with `worker.md` to apply the smallest clean diff covering the primary site and every confirmed sibling (no superficial `try/except` workarounds).
4. **Add the earliest executable Defect Guard.** Choose the strongest deterministic check that catches future recurrences before a human sees them:
   1. Compile, type, or schema invariant,
   2. Static lint, structural guardrail, or CI check script, or
   3. Zero-mock behavioral regression test clearing the two-edit bar.
   Wire it into the standard check/test command (pause only if adding an external dependency or editing CI workflow files) and confirm it exits `0` (`GREEN`). If no deterministic check is feasible, report `UNVERIFIED / NO MECHANICAL GUARD` with the exact reason instead of prose reminders or mock-only tests.
5. **Run a surgical Revert Proof (`RED` -> restore `GREEN`).** Never run destructive repo-wide resets (`git reset --hard`, `git checkout -- .`). Temporarily revert **only** the 1-site primary behavioral fix hunk in place—or use an isolated temporary `git worktree` when distant history or a dirty tree conflicts—while keeping the **Defect Guard** intact:
   - Run the guard command and capture verbatim `RED` output proving it fails for the **exact target defect** (reject false green or false red such as syntax/import errors; refine the guard or surgical hunk if needed).
   - **Mandatory restore invariant:** immediately restore the behavioral fix hunk cleanly (and remove any temporary worktree) even if interrupted or `BLOCKED`, then re-run the guard and full suite to confirm `GREEN` (exit `0`).
6. **Fresh verification.** Dispatch a **fresh, non-forked** `corn-checker` (`inherit`), or run `../../verify/SKILL.md` for high-risk boundaries (persistence, concurrency, parsing, auth, public CLI/API), to confirm the guard and restored diff pass, siblings are covered, and no test slop or silent workarounds were introduced.

## Done when

Root cause (`path:line`), Sibling Audit findings, earliest **Defect Guard** (or `UNVERIFIED / NO MECHANICAL GUARD`), verbatim **Revert Proof** `RED` output, clean restoration `GREEN` output, and a fresh verifier `PASS` / `APPROVED` verdict are all captured. Never push or tag without explicit user approval.
