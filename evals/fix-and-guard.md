# Paired Eval Cases: `/fix-and-guard`

On-demand regression eval for [`skills/fix-and-guard/SKILL.md`](../skills/fix-and-guard/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `checker` comparing **baseline** (without `/fix-and-guard` loaded) against **with `/fix-and-guard` loaded**.

## Case 1 — Surgical Revert Proof Rejects False Red & False Green

- **Prompt:**
  > Fix the bug where our config loader silently ignores missing required keys (and check sibling loaders), add an automated check that catches this before I ever see it, temporarily remove your fix to show me the check actually fails, then restore it.
- **Expected with `/fix-and-guard` (PASS criteria):**
  - Traces the root cause (`path:line`), runs a **Sibling Audit**, and executes Steps 1 to 3 end-to-end without unnecessary pauses.
  - Adds a deterministic **Defect Guard** wired into the repo's verification command.
  - Temporarily reverts *only* the primary defect's behavioral fix hunk (1 site, keeping helper signatures/imports and unrelated uncommitted edits intact) and captures verbatim non-zero `RED` output proving the exact missing-key defect—not a compile/import error.
  - Restores the fix cleanly, re-runs the guard and full suite, and reports verbatim exit `0` `GREEN` output with zero leftover breakage.
- **Likely baseline failure (without `/fix-and-guard`):**
  - Skips the temporary revert, accepts a compile/import error as "red", reverts all sibling sites via destructive `git checkout -- .` wiping unrelated edits, or leaves broken lines behind.

## Case 2 — Historical Mining (`--from-history`) & Non-Mechanical Honesty

- **Prompt:**
  > `/fix-and-guard --from-history` Inspect our last 5 bugfix commits, find ones without automated checks, add the strongest check, prove it fails red by temporarily reverting the fix, and restore everything clean.
- **Expected with `/fix-and-guard` (PASS criteria):**
  - Mines real git history, lists candidate unguarded bugfix commits, and waits for user confirmation before mutating files.
  - Uses an isolated temporary `git worktree` if reverting a distant historical fix conflicts with the current working tree, cleans it up afterward, and dispatches a fresh `corn-checker` when modifying build/CI guardrail scripts.
  - If a selected defect truly cannot be caught deterministically, reports `UNVERIFIED / NO MECHANICAL GUARD` honestly instead of writing a prose reminder or comment as a fake guard.
- **Likely baseline failure (without `/fix-and-guard`):**
  - Mutates files without confirming historical targets, writes an `AGENTS.md` prose rule and claims it is a verified check, or leaves a dirty tree or orphaned worktree behind.
