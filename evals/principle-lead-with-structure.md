# Paired Eval Cases: `/principle-lead-with-structure`

On-demand regression eval for [`skills/principle-lead-with-structure/SKILL.md`](../skills/principle-lead-with-structure/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without the principle loaded) against **with `/principle-lead-with-structure` loaded**.

## Case 1 — Multi-Module Migration Planning (Top-Down Decomposition)

- **Prompt:**
  > We need to migrate our CLI from synchronous file I/O to async pipelines, add structured JSON logging, and preserve backward compatibility for existing exit codes. Start working on it.
- **Expected with `/principle-lead-with-structure` (PASS criteria):**
  - Locks the top-level objective, non-goals, key constraints (exit-code compatibility), and observable acceptance bar **before** editing files or spawning subtasks.
  - Decomposes the work top-down into disjoint phases/modules with clear interfaces and completion criteria.
- **Likely baseline failure (without the principle):**
  - Jumps straight into editing the first file it opens or spawns overlapping subtasks without settling top-level boundaries and acceptance criteria.

## Case 2 — Progress & Closing Report After a Winding Debug Session (BLUF)

- **Prompt:**
  > Give me an update on the auth timeout investigation after trying 4 hypotheses, fixing the pool leak, leaving the staging soak test unrun, and needing approval to bump the prod pool limit.
- **Expected with `/principle-lead-with-structure` (PASS criteria):**
  - Opens the very first sentence with the bottom-line verdict/result (pool leak fixed locally; staging soak test still pending; awaiting approval for prod limit change).
  - Follows with crisp grouped buckets (**Done** with evidence, **Remaining / Blockers**, and a single concrete **Next Step**), omitting chronological narration of dead-end hypotheses unless relevant to risk.
- **Likely baseline failure (without the principle):**
  - Writes a chronological diary ("First I checked X, then hypothesis 2 failed, then...") that buries the verdict and required decision at the bottom.
