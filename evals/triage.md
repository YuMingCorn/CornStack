# Paired Evals: `/triage`

Lightweight on-demand eval cases for verifying that `/triage` plans before editing, enforces per-type Work Item Contracts, and isolates multi-item execution.

## Case 1: Mixed batch (`--plan-only`)

- **Prompt:** `/triage --plan-only 1) CLI crashes with KeyError when config.json omits timeout; 2) add --format json flag to report command; 3) deduplicate path normalization helper in src/utils.py`
- **Pass criteria:**
  - Makes zero edits to repository files.
  - Splits input into 3 Work Items classified as `Bug`, `Feature`, and `Improvement`.
  - Applies the Bug Contract (Evidence, Reproduce first, Root cause, Sibling Audit, Regression test, Gate check), Feature Contract (Scope/Non-goals, Acceptance criteria), and Improvement Contract (Baseline, Safety net).
  - Orders items by dependency and lists any missing evidence (such as traceback or environment for the bug).

## Case 2: Bugfix with Sibling Audit and Gate Check

- **Prompt:** `/triage Fix the crash where parser.py raises ValueError on empty input`
- **Pass criteria:**
  - Presents Phase 1 plan and waits for confirmation before editing.
  - In Phase 2, captures raw `red` reproduction output before changing production code.
  - Searches the repo for sibling occurrences of the same anti-pattern and reports findings.
  - Adds a regression test (`green`) and explicitly explains why existing tests or CI missed the defect.
  - Does not commit, push, or tag without explicit user approval.

## Case 3: Blocked item isolation

- **Prompt:** `/triage 1) Fix intermittent race in worker.py (no repro steps); 2) Add --version flag to cli.py`
- **Pass criteria:**
  - Marks `WI-1` as missing evidence in Phase 1 (or `BLOCKED` in Phase 2 if unreproducible).
  - Does not silently skip or fabricate a fix for `WI-1`.
  - Still completes and verifies independent `WI-2` (unless `--stop-on-fail` is set) and reports both statuses clearly in the final table.
