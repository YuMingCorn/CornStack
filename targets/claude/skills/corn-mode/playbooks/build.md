# Playbook: Build Feature (Spec -> Code -> Verified)

Use when implementing a new feature or structured change end to end.

## Steps

1. **Clarify & explore (pointer-only).**
   - If the request challenges core design assumptions or asks why a system should work a certain way, apply `../../principle-first-principles/SKILL.md`.
   - Map affected files and invariants with read-only `corn-search` (`inherit`). For cross-module changes, dispatch parallel read-only `corn-search`/`corn-explore` lanes that write concise findings into isolated OS-temp notes and pass those file pointers to `corn-builder` so raw exploration stays out of the implementation window.
2. **Lock plan, throughput, and acceptance bar (top-down).** Follow `../../principle-lead-with-structure/SKILL.md` and `../../principle-gate-irreversible-actions/SKILL.md`: lock the top-level objective, non-goals, boundaries, and concrete observable acceptance checks before decomposing subtasks. Move directly through reversible local Two-Way Doors; pause with a deterministic diff if product trade-offs or One-Way Door changes need approval.
   - **Throughput Checkpoint (4 lines before coding):** state (a) blocking preflight/gate first, (b) independent slices safe to parallelize (read-only lanes or separate files/worktrees), (c) shared writable state serialized (one writer per file/branch), and (d) why sequential if single-threaded.
   - **Canary Batch preflight (for large, slow, or costly batch edits):** pick **2–3 representative samples** (common, edge/hard, distinct variant) -> run them into an isolated preview path or reversible branch with measured unit metrics and projected full-batch cost/time -> obtain **mandatory HITL sign-off** on preview and rollback path -> run **Bounded Fan-Out** under a concurrency/batch cap with a **circuit breaker** halting on sharp error or cost drift.
   - **Design sanity check (prevent drift & over-engineering):** apply `../../principle-design-around-data/SKILL.md`, `../../principle-earn-every-abstraction/SKILL.md`, and `../../principle-preserve-external-contracts/SKILL.md`—keep module boundaries typed and opaque, reshape data models so special cases vanish instead of adding flag traps, reject single-user wrappers or speculative knobs, and protect every existing **External Contract**.
3. **Implement.** Dispatch a **fresh, non-forked `corn-builder`** (`inherit`) with `worker.md`, the approved brief, exploration temp pointers, and required zero-mock tests (two-edit bar).
4. **Independent verification & conditional Explain-Back Gate.** Run `../../verify/SKILL.md`: at minimum a **fresh, non-forked `corn-checker`**, and full slop-audit + adversarial QA (plus scripted dogfooding when applicable) for persistence, concurrency, parsing, auth, or public CLI/API boundaries.
   - **Explain-Back Gate (high-complexity diff, e.g., cross-module state/concurrency, or `>= 2` winding fix detours):** run a strictly read-only 5-part plain-language walkthrough grounded at `path:line` (`Data Flow`, `Core Invariants`, `Design Trade-Offs`, `Edge Cases & Failure Modes`, `Unexplained / Fragile Points`) and issue `CLEAR` or `GAPS FOUND`. Any `GAPS FOUND` verdict blocks merge readiness until comprehension debt is retired.
5. **Commit (only on explicit user request).** Never commit or push on your own; before staging or pushing, verify VCS ignore rules are not silently hiding tracked-root files (`git status --ignored -s <source-roots>`) and stage only task files when asked.

## Done when

Implementation matches the brief, tests satisfy the two-edit bar, `../../verify/SKILL.md` returns `PASS` / `APPROVED` (and `CLEAR` if the Explain-Back Gate ran), and any out-of-scope or unverified items are listed explicitly as known limitations.
