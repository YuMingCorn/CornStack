# Playbook: Session Handoff (Pause / Pickup / Branch Hygiene)

Use when pausing long work, resuming from a prior session, coordinating parallel sessions, or cleaning up accumulated branches and worktrees.

## Steps

1. **Snapshot ground truth (read-only).** Inspect live VCS state before summarizing or continuing: active branch, uncommitted diff (`git status -s`), active worktrees (`git worktree list`), open PRs, and latest CI status. Never rely on memory or stale markdown summaries.
2. **Separate verified state from open work (BLUF-first).** Follow `../../principle-lead-with-structure/SKILL.md`: open with a 1-sentence bottom-line status, then produce or update a concise 4-section status ledger:
   - **Verified Done:** merged or green commits and checks backed by raw evidence.
   - **In-Flight & Ownership:** active branches, worktrees, and open PRs (flagging any concurrent-session overlap so two sessions never mutate the same branch or working tree).
   - **Blockers & Decisions:** unresolved failures, failing CI jobs, or product choices awaiting approval.
   - **Exact Next Step:** the single concrete command or scoped brief to resume without re-discovery.
3. **Converge and clean up (One-Way Door gate).** Follow `../../principle-gate-irreversible-actions/SKILL.md`: before deleting remote branches, force-removing worktrees, or merging PRs, present the exact commands/targets and rollback impact and wait for explicit approval.

## Done when

The status ledger reflects live VCS, PR, and CI ground truth, concurrent write scopes are separated, and the next resumable action is stated in one concrete step.
