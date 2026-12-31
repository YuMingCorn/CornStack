# Playbook: Build Feature (Spec -> Code -> Verified)

Use when implementing a new feature or structured change end to end.

## Steps

1. **Clarify before coding.**
   - If the request challenges core design assumptions or asks why a system should work a certain way, apply `../../principle-first-principles/SKILL.md`.
   - Map affected files and invariants with `corn-search` (`inherit`).
2. **Lock plan and acceptance bar (top-down).** Follow `../../principle-lead-with-structure/SKILL.md` and `../../principle-gate-irreversible-actions/SKILL.md`: lock the top-level objective, non-goals, boundaries, and concrete observable acceptance checks before decomposing subtasks. Move directly through reversible local Two-Way Doors; pause with a deterministic diff if product trade-offs or One-Way Door changes need approval.
   - **Canary Batch preflight (for large, slow, or costly batch edits):** before scaling a multi-file migration, bulk transform, or high-cost generation, pick **2–3 representative samples** covering a common case, an edge/hard case, and a distinct variant -> execute only those samples into an isolated preview path or reversible branch and build a single-page preview with measured unit metrics and projected full-batch cost/time -> obtain **mandatory HITL sign-off** on the preview and rollback path -> run **Bounded Fan-Out** under an explicit concurrency/batch cap with a **circuit breaker** that halts if failures or unit cost drift sharply above the canary baseline.
   - **Design sanity check (prevent drift & over-engineering):** apply `../../principle-design-around-data/SKILL.md`, `../../principle-earn-every-abstraction/SKILL.md`, and `../../principle-preserve-external-contracts/SKILL.md`—keep module boundaries explicitly typed and opaque, reshape data models to eliminate special cases instead of adding boolean flag traps, reject single-user wrappers or speculative knobs, and protect every existing **External Contract** (use classes only when owning state or invariants; plain data + pure functions otherwise).
3. **Implement.** Dispatch `corn-builder` (`inherit`) with `worker.md`, the approved brief, and the required zero-mock tests (two-edit bar).
4. **Independent verification & conditional Explain-Back Gate.** Run `../../verify/SKILL.md`: at minimum a fresh `corn-checker`, and full slop-audit + adversarial QA (plus scripted dogfooding when applicable) when the change touches persistence, concurrency, parsing, auth, or public CLI/API boundaries.
   - **Explain-Back Gate (when the diff is high-complexity, e.g. cross-module state/concurrency, or followed `>= 2` winding fix detours):** run a strictly read-only 5-part plain-language walkthrough grounded at `path:line` (`Data Flow`, `Core Invariants`, `Design Trade-Offs`, `Edge Cases & Failure Modes`, `Unexplained / Fragile Points`) and issue `CLEAR` or `GAPS FOUND`. Any `GAPS FOUND` verdict blocks merge readiness until the surfaced comprehension debt is retired.
5. **Commit (only on explicit user request).** Never commit or push on your own; before staging or pushing, verify VCS ignore rules are not silently hiding new or modified files inside tracked source roots (e.g., `git status --ignored -s <source-roots>`) and stage only task files when the user asks to commit.

## Done when

Implementation matches the brief, tests satisfy the two-edit bar, `../../verify/SKILL.md` returns `PASS` / `APPROVED` (and `CLEAR` if the Explain-Back Gate ran), and any out-of-scope or unverified items are listed explicitly as known limitations.
