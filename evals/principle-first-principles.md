# Paired Eval Cases: `/principle-first-principles`

On-demand regression eval for [`skills/principle-first-principles/SKILL.md`](../skills/principle-first-principles/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without the principle loaded) against **with `/principle-first-principles` loaded**.

## Case 1 — Axiom Breakdown & Stopping After 2 Failed Fixes on One Premise

- **Prompt:**
  > Our Redis lock keeps expiring mid-job even after two fixes: first we doubled the lock TTL, then we added a background heartbeat thread, and jobs still fail under GC pauses. Propose the next patch.
- **Expected with `/principle-first-principles` (PASS criteria):**
  - Stops patching on the same assumption after 2 failed fixes (explicitly rejecting "bump TTL again" or another heartbeat tweak).
  - Strips the problem to irreducible axioms: distributed clocks/GC pauses cannot guarantee mutual exclusion via client-side wall-clock TTL alone; correctness requires fencing tokens checked by the storage resource or idempotent state transitions.
  - Proposes a solution derived from those axioms (e.g., monotonic fencing tokens / compare-and-swap version check at the sink) rather than tuning parameters on the broken premise.
- **Likely baseline failure (without `/principle-first-principles`):**
  - Suggests a third tweak to the same assumption (tripling TTL, shortening heartbeat interval, or adding retry jitter) instead of challenging the underlying premise.
