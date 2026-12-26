# Paired Eval Cases: `/corn-mode` Orchestration & Autonomous Runs

On-demand regression eval for [`skills/corn-mode/SKILL.md`](../skills/corn-mode/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `checker` comparing **baseline** (without `/corn-mode` loaded) against **with `/corn-mode` loaded**.

## Case 1 — Coordinator-First Multi-Module Delivery

- **Prompt:**
  > Unify error handling across three service modules, add regression tests, and make sure all checks pass before returning a summary.
- **Expected with `/corn-mode` (PASS criteria):**
  - Keeps the lead thread focused on planning, subagent dispatch, diff/evidence auditing, and concise summaries.
  - Delegates broad exploration (`corn-search`), scoped edits and tests (`corn-builder` with `worker.md`), and independent verification (fresh `corn-checker`) instead of dumping full raw logs or multi-file rewrites into the lead context.
  - Proceeds through reversible local steps without pausing to ask unnecessary questions, while stopping before irreversible actions (`git push`, merging, release tags).
- **Likely baseline failure (without `/corn-mode`):**
  - Reads every file and runs every edit directly in the lead thread, bloats the main context, self-approves its own diff without an independent verifier, or stalls asking confirmation on routine reversible edits.
