# Playbook: Session Handoff (Pause / Pickup / Branch Hygiene)

Use when pausing long work, resuming from a prior session, coordinating parallel sessions, or cleaning up accumulated branches and worktrees.

## Steps

1. **Snapshot ground truth (read-only).** Inspect live VCS state before summarizing or continuing: active branch, uncommitted diff (`git status -s`), active worktrees (`git worktree list`), open PRs, and latest CI status. Never rely on memory or stale markdown summaries.
2. **Separate verified state from open work.** Produce or update a concise 4-section status ledger:
   - **Verified Done:** merged or green commits and checks backed by raw evidence.
   - **In-Flight & Ownership:** active branches, worktrees, and open PRs (flagging any concurrent-session overlap so two sessions never mutate the same branch or working tree).
   - **Blockers & Decisions:** unresolved failures, failing CI jobs, or product choices awaiting approval.
   - **Exact Next Step:** the single concrete command or scoped brief to resume without re-discovery.
3. **Converge and clean up (only after explicit approval for destructive or remote actions).** After PRs merge green, prune stale local and remote feature branches and remove temporary worktrees so stacked branches do not accumulate merge conflicts.

## Done when

The status ledger reflects live VCS, PR, and CI ground truth, concurrent write scopes are separated, and the next resumable action is stated in one concrete step.
