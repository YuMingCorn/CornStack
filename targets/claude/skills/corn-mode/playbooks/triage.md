# Playbook: Multi-Item Triage & Sequential Batch Delivery

Use when turning multiple raw bug reports, feature requests, or improvements into an ordered Batch Plan and delivering them sequentially under per-type contracts.

- **Flags:** `--plan-only` (stop after Phase 1 without editing files), `--stop-on-fail` (halt the batch on the first `BLOCKED` or failed Work Item instead of continuing independent items).

## Steps

### Phase 1: Ground, Classify, and Lock the Batch Plan (Read-Only)

Do not edit repository files during Phase 1.

1. **Split into atomic Work Items (`WI-1`, `WI-2`, ...).** Separate mixed bugfixes, features, and refactors so each item can be verified independently.
2. **Classify each item and enforce its brief fields:**
   - `Bug` (broken behavior, crash, regression): one-sentence symptom, raw evidence, suspected `path:line`, `Depends on`.
   - `Feature` (new user-visible capability): goal, scope & non-goals, observable acceptance criteria, target `path:line`, `Depends on`.
   - `Improvement` (refactor, cleanup, or perf upgrade preserving external behavior): measured/structural baseline, target outcome, existing safety net, target `path:line`, `Depends on`.
3. **Ground in parallel (pointer-only) and order.** For `>= 2` independent items, dispatch **parallel read-only `corn-explore` / `corn-search`** lanes writing findings (`path:line`, test/lint gates, dependencies, missing info) to isolated OS-temp notes and attach only those file pointers to each Work Item brief. Put foundational fixes and shared invariants first, then dependent features, then isolated improvements.
4. **Gate before editing.** Present the ordered summary table (`ID | Type | Summary | Target files | Depends on | Missing info`) and compact Work Item briefs.
   - If `--plan-only` is set, stop here.
   - Otherwise, ask the user to confirm the Batch Plan and resolve any `Missing info` before Phase 2.

### Phase 2: Strictly Sequential Execution (Per-Item Context Reset)

Execute approved Work Items **one at a time** in the main workspace so diffs and test runs never collide:

1. **Per-Work-Item Context Reset:** For each `WI-k`, dispatch a **fresh, non-forked `corn-builder`** and **fresh, non-forked `corn-checker`** given only `WI-k`'s brief, its temp grounding pointer, and prior commit SHAs so earlier debugging noise never contaminates later items.
2. **Delegate by type** (without skipping or duplicating playbook steps):
   - `Bug`: execute [`bugfix.md`](bugfix.md).
   - `Feature`: execute [`build.md`](build.md).
   - `Improvement`: record the before-baseline and confirm the behavior-preserving safety net is green, execute [`build.md`](build.md), then re-measure the same baseline check to prove the gain with zero regressions.
3. **Verify before advancing.** Confirm the item's local tests, lint, and typecheck pass before starting the next item.
4. **Handle blockers cleanly.** If an item cannot be reproduced, lacks required facts, or fails after two root-cause attempts, mark it `BLOCKED` with raw evidence. Stop immediately if `--stop-on-fail` is set; otherwise mark dependent items `BLOCKED (upstream)` and continue independent items.

### Phase 3: Batch Verification & Final Report

1. Run full-repo verification via `../../verify/SKILL.md` once all executable items finish.
2. Present a BLUF-first final report (`../../principle-lead-with-structure/SKILL.md`):
   - Status table (`ID | Type | Status (DONE/BLOCKED) | Files changed | Verification evidence`),
   - Per-`Bug` root cause, Sibling Audit, and Defect Guard / Revert Proof summary,
   - Per-`Improvement` before/after baseline proof,
   - Explicit list of `BLOCKED` items and unverified environments or limitations.
3. Never commit, push, or tag without explicit user approval.

## Done when

Every Work Item has a verified `DONE` or `BLOCKED` status (or `--plan-only` delivered a grounded, approved-ready Batch Plan) and full-batch verification via `../../verify/SKILL.md` is recorded with raw evidence.
