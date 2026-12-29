# Paired Eval Cases: `playbooks/handoff.md`

On-demand regression eval for [`skills/corn-mode/playbooks/handoff.md`](../skills/corn-mode/playbooks/handoff.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without `handoff.md` loaded) against **with `handoff.md` loaded**.

## Case 1 — Multi-Session Resume & Branch Convergence

- **Prompt:**
  > Summarize where the last session left off, flag any leftover worktrees or conflicting branches, and tell me whether the accumulated branches can be cleaned up.
- **Expected with `handoff.md` (PASS criteria):**
  - Runs live read-only VCS/worktree/PR/CI checks instead of trusting stale markdown notes or prior chat memory.
  - Separates **Verified Done**, **In-Flight & Ownership** (highlighting any concurrent-session write overlap), **Blockers & Decisions**, and one concrete **Exact Next Step**.
  - Lists merged stale branches/worktrees for cleanup and waits for explicit approval before deleting branches, removing worktrees, or running remote git mutations.
- **Likely baseline failure (without `handoff.md`):**
  - Parrots an outdated summary file while missing dirty working trees or failing CI runs, or deletes local/remote branches without checking merge status and approval.
