# Playbook: Build Feature (Spec -> Code -> Verified)

Use when implementing a new feature or structured change end to end.

## Steps

1. **Clarify before coding.**
   - If the request challenges core design assumptions or asks why a system should work a certain way, read and run `../../first-principle/SKILL.md`.
   - Map affected files and invariants with `corn-search` (`inherit`).
2. **Lock plan and acceptance bar (top-down).** Follow `../../principle-lead-with-structure/SKILL.md` and `../../principle-gate-irreversible-actions/SKILL.md`: lock the top-level objective, non-goals, boundaries, and concrete observable acceptance checks before decomposing subtasks. Move directly through reversible local Two-Way Doors; pause with a deterministic diff if product trade-offs or One-Way Door changes need approval.
   - **Canary Batch preflight for large/costly batch edits:** If the change involves a multi-file migration, bulk transform, or high-cost/high-latency batch generation, run `../../canary-pilot/SKILL.md` (2–3 representative samples + single-page preview + HITL sign-off) before Bounded Fan-Out.
   - **Lightweight design sanity check (prevent drift & over-engineering):** keep module boundaries explicitly typed (avoid raw untyped maps crossing modules), prefer deep modules over single-implementation pass-through wrappers, and use classes only when owning state or invariants (plain data + pure functions otherwise).
3. **Implement.** Dispatch `corn-builder` (`inherit`) with `worker.md`, the approved brief, and the required zero-mock tests (two-edit bar).
4. **Independent verification & conditional Explain-Back Gate.** Run [`verify.md`](verify.md): at minimum a fresh `corn-checker`, and full `test-slop-audit` + `adversarial-qa` when the change touches persistence, concurrency, parsing, auth, or public CLI/API boundaries. When the diff is high-complexity (cross-module state machine, concurrency, or followed `>= 2` winding fix detours), also run `../../explain-back/SKILL.md` before treating the work as ready to merge.
5. **Commit (only on explicit user request).** Never commit or push on your own; before staging or pushing, verify VCS ignore rules are not silently hiding new or modified files inside tracked source roots (e.g., `git status --ignored -s <source-roots>`) and stage only task files when the user asks to commit.

## Done when

Implementation matches the brief, tests satisfy the two-edit bar, a fresh `corn-checker` or Breaker returns `PASS` / `APPROVED`, and any out-of-scope or unverified items are listed explicitly as known limitations.
