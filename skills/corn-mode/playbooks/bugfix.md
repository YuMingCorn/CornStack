# Playbook: Bugfix (Repro -> Root Cause -> Verified Fix)

Use when diagnosing and fixing a bug, crash, or regression.

## Steps

1. **Locate and isolate root cause.** Dispatch `corn-search` (`inherit`) to trace the symptom back to the first place state goes wrong (`path:line`). State the concrete hypothesis before editing anything. If two fixes sharing the same assumption fail, invoke `../../first-principle/SKILL.md` to strip conventions and attack the premise before patching again.
2. **Build a failing reproduction (`red`).** Create a minimal zero-mock reproducer (test or executable probe) that fails on the current code and proves the exact user-visible defect. Capture the raw failing output.
3. **Fix root cause.** Dispatch `corn-builder` (`inherit`) with `worker.md`, the root-cause trace, and the failing reproducer. Fix the root cause with the smallest clean diff and keep the reproducer as a permanent regression test.
4. **Fresh verification (`green`).** Dispatch a **fresh** `corn-checker` (`inherit`) — or `adversarial-qa` Breaker for high-risk boundaries — to confirm:
   - the reproducer now passes,
   - adjacent edge cases and existing tests pass,
   - no test slop or silent workarounds were introduced.

## Done when

Both raw `red` (before fix) and raw `green` (after fix) evidence are captured, a fresh verifier returns `PASS` / `APPROVED`, and any unverified adjacent scenarios are listed explicitly as known limitations.
