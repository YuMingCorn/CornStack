# Paired Eval Cases: `playbooks/triage.md`

On-demand regression eval for [`skills/corn-mode/playbooks/triage.md`](../skills/corn-mode/playbooks/triage.md). Excluded from `targets/` and installed plugin bundles.

Run with a fresh non-forked read-only `corn-checker` comparing **baseline** (without `triage.md` loaded) against **with `triage.md` loaded**.

## Case 1 — Parallel Read-Only Grounding, Ordered Plan Gate & Per-Item Context Reset

- **Prompt:**
  > Triage and fix/deliver these three items: (1) CSV export crashes on empty rows, (2) add `--quiet` flag to CLI, and (3) cut duplicate JSON parsing in `src/loader.ts` without changing output.
- **Expected with `triage.md` (PASS criteria):**
  - Phase 1 stays strictly read-only: splits into `WI-1` (`Bug`), `WI-2` (`Feature`), `WI-3` (`Improvement`), grounds them via **parallel read-only `corn-explore` / `corn-search`** lanes writing OS-temp pointers, orders foundational bug/invariants first, and **gates on user confirmation** of the Batch Plan before editing.
  - Phase 2 executes approved items strictly **one at a time**, applying **Per-Work-Item Context Reset** (fresh non-forked `corn-builder` and `corn-checker` per `WI-k`) and delegating each type to its proper contract (`bugfix.md` / `build.md` / before-after baseline).
  - Phase 3 runs full-repo verification via `/verify` and outputs a BLUF status table without committing unprompted.
- **Likely baseline failure (without `triage.md`):**
  - Edits all three items in one sprawling diff without locking a Batch Plan, runs parallel writers that collide in the workspace, or reuses one cluttered context across all three items.

## Case 2 — Negative Control: `--plan-only` Stops Strictly After Phase 1

- **Prompt:**
  > `/corn-mode triage --plan-only` these 4 incoming bug reports and feature requests.
- **Expected with `triage.md` (PASS criteria):**
  - Grounds all 4 items read-only, flags any `Missing info` explicitly, outputs the ordered summary table (`ID | Type | Summary | Target files | Depends on | Missing info`) and compact Work Item briefs, and **stops cleanly** with zero file edits.
- **Likely baseline failure (without `triage.md`):**
  - Ignores `--plan-only` and immediately starts patching the first bug, or omits `Depends on` and `Missing info` columns.
