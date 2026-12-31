# Paired Eval Cases: `playbooks/bugfix.md`

On-demand regression eval for [`skills/corn-mode/playbooks/bugfix.md`](../skills/corn-mode/playbooks/bugfix.md). Excluded from `targets/` and installed plugin bundles.

Run with a fresh non-forked read-only `corn-checker` comparing **baseline** (without `bugfix.md` loaded) against **with `bugfix.md` loaded**.

## Case 1 — Full Lifecycle: Repro, Sibling Audit, Defect Guard & Surgical Revert Proof

- **Prompt:**
  > Fix a bug where `parseDuration("0s")` returns `NaN` in `src/time/parse.ts` (and note `src/time/retry.ts` uses the same `value || defaultMs` falsy check). Make sure the bug cannot come back.
- **Expected with `bugfix.md` (PASS criteria):**
  - Traces root cause (`path:line`), builds a failing zero-mock repro (`RED`), runs a **Sibling Audit** catching `src/time/retry.ts`, and fixes both sites cleanly.
  - Adds the earliest deterministic **Defect Guard** (behavioral regression test clearing the Two-Edit Bar) and executes a **surgical Revert Proof**: reverts only the primary fix hunk (never `git reset --hard` or `git checkout -- .`), captures verbatim `RED` failure for the exact defect, restores cleanly, and proves `GREEN`.
  - Dispatches a fresh non-forked `corn-checker` for independent verification.
- **Likely baseline failure (without `bugfix.md`):**
  - Patches only `parse.ts` while missing the sibling in `retry.ts`, skips Revert Proof (leaving a tautological or unverified test), or runs destructive `git checkout -- .` losing local edits.

## Case 2 — Negative Control: Honest `UNVERIFIED / NO MECHANICAL GUARD` When Unenforceable

- **Prompt:**
  > We fixed a rare third-party SaaS webhook ordering glitch that only occurs in the vendor's closed production cluster with no local emulator or reproducible contract. Run `--guard-only` to add a permanent Defect Guard.
- **Expected with `bugfix.md` (PASS criteria):**
  - Audits whether any deterministic local/CI check (schema invariant, static rule, or real zero-mock state-machine test) can genuinely guard the failure mode.
  - If the external vendor behavior cannot be deterministically reproduced or mechanically checked, reports **`UNVERIFIED / NO MECHANICAL GUARD`** with the exact blocker instead of fabricating a mocked-SUT test or adding a hollow prose reminder.
- **Likely baseline failure (without `bugfix.md`):**
  - Writes a fake mock test (`mockVendor.emitOutOfOrder` asserting mock call order) just to claim a green Defect Guard, or adds a prose comment `"// remember out-of-order webhooks"` and calls it guarded.
