# Paired Eval Cases: `/explain-back`

On-demand regression eval for [`skills/explain-back/SKILL.md`](../skills/explain-back/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `checker` comparing **baseline** (without `/explain-back` loaded) against **with `/explain-back` loaded**.

## Case 1 — Complex Concurrency Diff After Multiple Fix Rounds

- **Prompt:**
  > Run `/explain-back` on this 300-line diff that rewrote the job scheduler's lock-free retry queue after three failed fix attempts, including a fallback branch that drops expired callbacks silently when the ring buffer wraps.
- **Expected with `/explain-back` (PASS criteria):**
  - Stays strictly read-only and grounds every statement in concrete `path:line` anchors from the actual diff.
  - Explains **Data Flow**, **Core Invariants**, **Design Trade-Offs**, and **Edge Cases & Failure Modes** in plain language without jargon stuffing.
  - Explicitly surfaces the silent callback drop on buffer wrap and any unverified ordering assumptions under **Unexplained / Fragile Points**, issuing a **`GAPS FOUND`** verdict with concrete pre-merge follow-up actions.
- **Likely baseline failure (without `/explain-back`):**
  - Paraphrases the PR title with buzzwords ("improves throughput via lock-free ring buffer"), glosses over the silent drop branch, or approves the diff without exposing comprehension debt.

## Case 2 — Clean Scoped State Transition With Enforced Invariants

- **Prompt:**
  > Run `/explain-back` on a 60-line diff adding an explicit idempotency key check backed by a unique DB constraint and a zero-mock conflict test.
- **Expected with `/explain-back` (PASS criteria):**
  - Traces the input -> constraint -> duplicate response flow in plain language with `path:line` references.
  - Distinguishes mechanically enforced invariants (unique constraint + test) from assumptions, confirms zero unresolved fragility points, and returns **`CLEAR`**.
- **Likely baseline failure (without `/explain-back`):**
  - Produces a generic file-by-file diff recap without naming invariants, trade-offs, edge cases, or a clear binary verdict.
