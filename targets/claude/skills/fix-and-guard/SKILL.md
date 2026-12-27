---
name: fix-and-guard
description: "Close the 3-step defect loop: fix the root cause, add the earliest deterministic Defect Guard to catch recurrences before a human sees them, then run a Revert Proof (temporarily remove only the behavioral fix to observe verbatim red failure, then restore green). Use only when the user types /fix-and-guard."
argument-hint: "[optional bug, --from-history, or --guard-only]"
disable-model-invocation: true
---

# Fix and Guard (Fix -> Defect Guard -> Revert Proof -> Restore)

Turn a current or historical defect into a permanently verified **Defect Guard**:

1. **Fix the defect** at its root cause (plus confirmed **Sibling Audit** sites).
2. **Add a Defect Guard** so every future occurrence fails before a human sees it.
3. **Run a Revert Proof** by temporarily removing only the behavioral fix hunk to capture verbatim `RED` failure output from the new check, then restoring the fix cleanly to confirm `GREEN`.

Reply in the user's language while preserving exact file paths, commands, and canonical English technical terms.

## Invocation and options

```text
/fix-and-guard <bug description, failing command, or file path>
/fix-and-guard --from-history [commit range or count]
/fix-and-guard --guard-only <already-applied fix or file path>
```

| Option or input | Default | Effect |
|---|---|---|
| Defect description, traceback, or path | Inspect working tree or ask one focused question | Runs Steps 1 to 3 end-to-end autonomously on the single target defect. |
| `--from-history [range]` | Off (default window: last 10 commits when omitted) | Mines git history for past bug fixes that shipped without a **Defect Guard**, lists candidates for user confirmation, then runs Steps 1 to 3 on approved targets. |
| `--guard-only` | Off | Assumes the fix is already applied; verifies root cause and siblings, then runs Step 2 (**Defect Guard**) and Step 3 (**Revert Proof** -> restore). |

**Autonomy gate:** Execute Steps 1 to 3 in one uninterrupted pass for a single reported defect. Pause for user confirmation only when picking targets in `--from-history` mode, or before adding a new external dependency or modifying CI workflow files.

## Defect Guard Hierarchy (Strongest First)

Choose the earliest executable, deterministic check that catches the defect before a human sees it:

1. **Compile, type, or schema invariant:** rejects invalid structure or contracts at edit or build time.
2. **Static lint, repo guardrail, or CI check script:** blocks broken conventions, missing wiring, or drift before commit or PR.
3. **Zero-mock behavioral or CLI regression test:** drives the real public boundary and clears the Two-Edit Bar (fails `RED` on behavior breaks, stays `GREEN` on internal refactors).

Only executable, deterministic checks qualify as a **Defect Guard**. If no mechanical check is feasible for this defect, report `UNVERIFIED / NO MECHANICAL GUARD` with the exact reason instead of substituting comments, prose reminders, or mock-only tests.

## Workflow

### Step 1: Fix the root cause and isolate the behavioral hunk

1. Trace the defect to the first invalid state (`path:line`) and run a **Sibling Audit** across the repository for other occurrences of the same root-cause anti-pattern.
2. Apply the smallest clean fix covering the primary defect and confirmed siblings (or, in `--from-history` / `--guard-only` mode, inspect the existing fix diff and patch any missed siblings).
3. Record the exact **behavioral fix hunk** of the primary defect separately from any newly introduced helper signatures, types, imports, or guard code so Step 3 can revert only the behavior cleanly.

Done when the root cause and confirmed siblings are fixed and the primary behavioral fix hunk is isolated from guard and interface code.

### Step 2: Encode and wire the Defect Guard

1. Answer explicitly: *"What single automated check would have caught this defect before the user ever saw it?"*
2. Implement the strongest feasible **Defect Guard** from the hierarchy above and wire it into the project's standard check or test command (pausing first only if adding an external tool or editing CI workflow files).
3. Run the guard command on the fixed codebase and confirm it exits `0` (`GREEN`) before starting Step 3.

Done when the **Defect Guard** is wired into an executable verification command and exits `0` on the fixed codebase.

### Step 3: Run the Revert Proof (`RED`) and restore (`GREEN`)

1. **Choose safe isolation:** Never run destructive repo-wide resets (`git reset --hard`, `git checkout -- .`) that could discard unrelated edits.
   - Default (scoped live/recent fix): apply a surgical in-place revert of **only** the primary behavioral fix hunk (1 site) while keeping the **Defect Guard** and any shared types/imports intact. If multiple independent **Defect Guards** were added, run one minimal 1-site **Revert Proof** per guard.
   - Fallback (distant `--from-history` commit or dirty-tree conflict): run the **Revert Proof** inside an isolated temporary `git worktree` (and remove the temporary worktree on completion).
2. **Capture verbatim `RED` proof:** Run the exact guard command against the reverted state and record the command, non-zero exit code, and unmodified failure lines.
3. **Reject false red and false green:** Confirm the failure message pinpoints the *exact target defect*—not a syntax error, compile error, missing import, or unrelated crash. If the guard still exits `0` (false green) or fails for the wrong reason (false red), restore the fix, refine the guard or surgical hunk, and repeat Step 3 until the reverted defect triggers the exact expected failure.
4. **Restore and verify `GREEN`:** Immediately restore the exact behavioral fix hunk, verify the working-tree diff holds only the intended fix plus **Defect Guard** with zero leftover breakage, and re-run both the guard and the full verification suite to capture exit code `0` (`GREEN`).
5. **Mandatory restore invariant:** If interrupted or blocked at any point in Step 3, always restore the fix (and clean up any temporary worktree) before exiting or reporting `BLOCKED`.
6. **Proportional independent check:** For multi-file core logic, build/CI guardrail scripts, or high-risk boundaries, dispatch a fresh read-only `corn-checker` to verify the restored diff and verbatim `RED`/`GREEN` evidence.

Done when verbatim `RED` proof (exact defect failure on temporary revert) and verbatim `GREEN` proof (clean restoration plus full suite pass) are both captured with zero leftover breakage.

## Output Contract

Deliver four evidence-backed sections (matching the **Evidence Contract**):

1. **Defect & Root Cause:** `path:line`, fix summary, and **Sibling Audit** findings.
2. **Added Defect Guard:** file path, why it catches future recurrences before a human sees them, and exact command (or `UNVERIFIED / NO MECHANICAL GUARD` if no deterministic check is feasible).
3. **Revert Proof (`RED`):** exact reverted scope (1-site hunk or temporary worktree), command, non-zero exit code, and verbatim failing output confirming the exact defect reason.
4. **Restore Proof (`GREEN`):** confirmation of clean restoration (and worktree cleanup if used), command, exit code `0`, full-suite result, and `corn-checker` verdict when triggered.
