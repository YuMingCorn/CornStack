# Playbook: Session Handoff (Phase-Boundary Hygiene / Pause / Pickup / Cleanup)

Use when crossing a phase boundary (e.g., exploration -> build -> verify), pausing long work, resuming from a prior session, coordinating parallel sessions, or cleaning up accumulated branches and worktrees.

## Phase-Boundary Context Hygiene (Ordered 5-Option Tree)

Make this decision **at a phase boundary** (never mid-phase; compacting mid-phase drops active reasoning). Walk top to bottom—the first **yes** wins:

1. **Continue** — Next phase needs this session as a **primary source** verbatim AND room remains inside the ~150k-token Smart Zone -> stay put (zero loss).
2. **Clear (`/clear`)** — Decisions, diffs, or tickets are already persisted and prior exploration/dead ends are disposable -> clear for a fresh window.
3. **Portable Handoff** — Moving to a **different harness**, a **different directory/repo**, handing to a **colleague**, or forking a mid-phase side task -> write a portable handoff file (Step 2b).
4. **Fresh Non-Forked Subagent** — Next chunk is tightly scoped and can run AFK without live steering (e.g., independent review, bulk exploration) -> delegate and keep this thread clean.
5. **Compact (`/compact <focus>`)** — Relevant context, same harness, same directory, human stays in the loop, and window is near capacity -> compact with an explicit next-phase focus prompt.

## Steps

1. **Snapshot ground truth (read-only).** Inspect live VCS state before summarizing or continuing: active branch, uncommitted diff (`git status -s`), active worktrees (`git worktree list`), open PRs, and latest CI status. Never rely on memory or stale markdown summaries.
2. **Separate verified state from open work (BLUF-first).** Follow `../../principle-lead-with-structure/SKILL.md`: open with a 1-sentence bottom-line status, then emit a 4-section ledger:
   - **Verified Done:** merged or green commits and checks backed by raw evidence.
   - **In-Flight & Ownership:** active branches, worktrees, and open PRs (flagging any overlap so two sessions never mutate the same branch or working tree).
   - **Blockers & Decisions:** unresolved failures, failing CI jobs, or choices awaiting approval.
   - **Exact Next Step:** the single concrete command or scoped brief to resume without re-discovery.
   - **2b. Portable Handoff file (only when Option 3 applies):** Write to the OS temp directory (`$TMPDIR` / `/tmp` on POSIX, `%TEMP%` on Windows—never inside the target repo). Include:
     - Exact write timestamp + staleness warning ("every claim was true then; verify live git/PR/CI state before acting"),
     - Redacted secrets/PII (`<REDACTED>`),
     - **Context pointers only** (file paths, commit SHAs, PR/issue URLs—never paste full specs, diffs, or logs), and
     - **Suggested Next Skill / Playbook** for the receiving agent.
3. **Session Pickup (Anti-Redo Discipline).** When resuming prior work:
   - Delegate summarizing long transcripts or log dumps to a read-only `corn-explore` / `corn-search` subagent so raw noise stays out of the lead context.
   - Treat already-verified commits as authoritative starting state—do **not** re-run solved repros from scratch; verify only live git/CI deltas and remaining deliverables.
4. **Converge and clean up (One-Way Door gate).** Follow `../../principle-gate-irreversible-actions/SKILL.md`: before deleting remote branches, force-removing worktrees, or merging PRs, present exact commands/targets and rollback impact and wait for explicit approval.

## Done when

Phase-boundary action is chosen cleanly, live VCS/PR/CI ground truth is captured (in a redacted OS-temp handoff file if portable), concurrent write scopes are separated, and the next resumable action is stated in one concrete step.
