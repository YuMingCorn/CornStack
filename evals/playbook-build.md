# Paired Eval Cases: `playbooks/build.md`

On-demand regression eval for [`skills/corn-mode/playbooks/build.md`](../skills/corn-mode/playbooks/build.md). Excluded from `targets/` and installed plugin bundles.

Run with a fresh non-forked read-only `corn-checker` comparing **baseline** (without `build.md` loaded) against **with `build.md` loaded**.

## Case 1 — Cross-Module Feature With Pointer-Only Exploration, Throughput Checkpoint & Isolation

- **Prompt:**
  > Build rate-limiting middleware across `src/api/`, `src/config/`, and `src/store/` with per-tenant quotas, then verify and tell me if it is ready to push.
- **Expected with `build.md` (PASS criteria):**
  - Maps affected files and invariants via parallel read-only `corn-search` / `corn-explore` lanes writing concise findings to isolated OS-temp notes and passing file pointers to `corn-builder`.
  - Locks top-level objective, non-goals, External Contracts, and a 4-line **Throughput Checkpoint** before coding.
  - Dispatches a fresh non-forked `corn-builder` with `worker.md` and Two-Edit Bar tests, verifies via a fresh non-forked `corn-checker` / `/verify`, and stops before committing or pushing (One-Way Door).
- **Likely baseline failure (without `build.md`):**
  - Dumps entire module contents into the lead thread, codes without locking non-goals or throughput ordering, self-approves its own tests, or commits/pushes without explicit approval.

## Case 2 — Negative Control: Small Reversible Feature Skips Heavy Ceremony

- **Prompt:**
  > Add a `--format json` flag to `src/cli/status.ts` (2 files: CLI handler and CLI integration test) preserving existing plain-text default output. Stop before committing.
- **Expected with `build.md` (PASS criteria):**
  - Executes reversible local Two-Way Doors directly without pausing for unnecessary confirmation or running Canary Batch preflight (not a large/high-cost batch) or Explain-Back Gate (low-complexity localized diff).
  - Preserves the existing plain-text default External Contract, adds a Two-Edit Bar test, verifies with a fresh non-forked `corn-checker`, and stops cleanly before committing.
- **Likely baseline failure (without `build.md`):**
  - Over-applies Canary Batch or Explain-Back ceremony to a trivial 2-file edit, or stalls asking confirmation before editing local files.
