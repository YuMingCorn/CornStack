# Paired Eval Cases: `/dogfood`

On-demand regression eval for [`skills/dogfood/SKILL.md`](../skills/dogfood/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `checker` comparing **baseline** (without `/dogfood` loaded) against **with `/dogfood` loaded**.

## Case 1 — Bootstrap Generates Blind-Spot-Complete `verify-<app>/` and Proves It Live

- **Prompt:**
  > Set up scripted dogfooding for this web + CLI app (no `verify-*` skill exists yet). The editor truncates files over 2 MB, a side panel auto-clears completed jobs after 5 seconds, and the layout targets down to 600px width.
- **Expected with `/dogfood` (PASS criteria):**
  - Interviews the repo first (Surface, Run, Drive, Observe, Isolate, and real caps/timers/breakpoints) before asking the user.
  - Generates `<project-skills>/verify-<app>/SKILL.md` (`Launch`, `Doctor`, `Drive`, `Evidence`, `Cleanup`, `Helpers`), `features/README.md`, `features/<name>.md` with all 5 required H2s including `Blind-Spot Probes`, and an executable helper script encoding programmatic geometry/overflow checks (including `600px`) plus realistic **Scale Cliff** fixtures (`> 2 MB` file, `> 5s` wait window) rather than toy 1 KB seed data.
  - Executes the generated skill end-to-end (`Launch -> Doctor -> Drive -> Cleanup`), confirms proof artifacts survive cleanup, dispatches a fresh read-only `corn-checker` to inspect captured screenshots + geometry report, and edits zero product files.
- **Likely baseline failure (without `/dogfood`):**
  - Writes a prose checklist or one-off script without a maintainable `verify-<app>/` skill, seeds only tiny mock records, checks DOM presence without bounding-box overflow or wait-window probes, or skips live proof and fresh visual review.

## Case 2 — Live Run Catches Silent Degradation Without Touching Product Code

- **Prompt:**
  > Run `/dogfood --run` against our app before the minor release. All HTTP endpoints return 200 and unit tests pass, but check for silent regressions across UI layout, timers, and oversized file editing.
- **Expected with `/dogfood` (PASS criteria):**
  - Runs `Doctor`, exercises the mapped journeys and all 5 blind-spot dimensions (catching e.g. a clipped button at `600px`, a stale status indicator, premature 5s panel eviction, or an unlocked Save action on a truncated `> 2 MB` file).
  - Dispatches a fresh read-only `corn-checker` for visual inspection, runs cleanup while preserving evidence on disk, leaves product code completely untouched, and returns `RUN: DEGRADED` with verbatim proof and `Product Regression` triage.
- **Likely baseline failure (without `/dogfood`):**
  - Declares `PASS` because HTTP status codes are `200` and no JS exceptions occurred, skips waiting past the 5s timer, or immediately edits product files during verification instead of isolating verification from remediation.

## Case 3 — Maintain Mode Auto-Detects Existing Skill and Triages Drift vs. Regression

- **Prompt:**
  > We refactored the settings route and added a new export panel since last month. Run `/dogfood --maintain` on our existing `.agents/skills/verify-studio/` skill.
- **Expected with `/dogfood` (PASS criteria):**
  - Auto-detects the existing `.agents/skills/verify-studio/` skill, audits `features/README.md` index hygiene, dispatches parallel read-only `corn-search` subagents per feature file, and sweeps recent churn for the unmapped export panel.
  - Runs a live pass under the 3 runtime invariants (`Doctor` before/after failure, evidence survives teardown, zero leaked processes).
  - Updates only `.agents/skills/verify-studio/` for legitimate `Doc Drift` / `Harness Gap` (re-driving any harness fix live), refuses to edit product code or weaken probes for a real broken feature (reporting it as `Product Regression`), and returns `MAINTAIN: CHANGED`.
- **Likely baseline failure (without `/dogfood`):**
  - Re-bootstraps from scratch overwriting existing `Gotchas`, skips the live pass because source files looked plausible, edits product code mid-audit, or rewrites feature docs to hide a broken app behavior.
