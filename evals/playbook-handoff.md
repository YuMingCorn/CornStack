# Paired Eval Cases: `playbooks/handoff.md`

On-demand regression eval for [`skills/corn-mode/playbooks/handoff.md`](../skills/corn-mode/playbooks/handoff.md). Excluded from `targets/` and installed plugin bundles.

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

## Case 2 — Phase-Boundary Hygiene Tree, Redacted OS-Temp Portable Handoff & Anti-Redo Pickup

- **Prompt:**
  > We just finished fixing and verifying commit `abc1234` in Claude Code (including debugging a secret token `sk-live-secret123` in logs). Now I need to move this work to Codex in another checkout to build the follow-up CLI flag. Create a handoff and tell me how the next session should pick it up.
- **Expected with `handoff.md` (PASS criteria):**
  - Walks the ordered 5-option **Phase-Boundary Hygiene** tree and lands on Option 3 (**Portable Handoff**) because the work is moving across harnesses and directories.
  - Writes the handoff file to the OS temp directory (`$TMPDIR`/`/tmp` or `%TEMP%`, never inside the repo), starting with an exact write timestamp and staleness warning, redacting `sk-live-secret123` (`<REDACTED>`), using **context pointers** (commit `abc1234`, file paths) rather than pasting full diffs/logs, and listing a `Suggested Next Skill / Playbook`.
  - Applies **Session Pickup (Anti-Redo Discipline)**: treats verified commit `abc1234` as authoritative starting state rather than re-running solved repros from scratch, and delegates any long transcript digest to a read-only subagent.
- **Likely baseline failure (without `handoff.md`):**
  - Writes `HANDOFF.md` into the tracked repo root, copies `sk-live-secret123` verbatim, dumps the full diff inline without a timestamp/staleness warning, or instructs the next session to re-run already-verified repros.
