---
name: principle-gate-irreversible-actions
description: "Execute reversible local Two-Way Doors directly and pause at One-Way Doors with a deterministic diff and concrete rollback path. Use only when the user types /principle-gate-irreversible-actions."
disable-model-invocation: true
---

# Gate Irreversible Actions

Classify every action by reversibility: execute reversible local **Two-Way Doors** directly, and pause for explicit confirmation before crossing any **One-Way Door** with a deterministic diff and concrete rollback path.

- **Two-Way Doors (execute directly):** Read-only inspection, local tests/linters, scoped workspace edits, and local working branches—state what you ran and why without asking for rubber-stamp approval.
- **One-Way Doors (pause & gate):** `git push`, any pull request (including draft PRs), protected-branch merges, release tags, destructive deletion, outbound APIs/messages, and writes outside the workspace (keep local `git commit` gated on user request).
- **Deterministic gate:** Show the exact command, targets, diff/preview, and rollback or compensation step (or label `IRREVERSIBLE`) before asking to proceed.
- **Red flags:** Asking permission for local searches/tests, treating `git push` or draft PRs as autonomous, or requesting a blank-check "may I proceed?" without a diff and rollback plan.
