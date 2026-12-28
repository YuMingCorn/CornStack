---
name: principle-gate-irreversible-actions
description: "Core execution-gating principle: execute reversible local Two-Way Door actions directly and require explicit human confirmation with a deterministic diff and compensation path before One-Way Door or high-blast-radius actions. Use only when the user types /principle-gate-irreversible-actions."
disable-model-invocation: true
---

# Gate Irreversible Actions

## The Principle

Classify every action by reversibility before executing it: move directly through **Two-Way Doors** (reversible, workspace-scoped actions) and stop for explicit human confirmation at **One-Way Doors** (irreversible or externally visible side effects), presenting a deterministic diff and a concrete compensation path.

## Why It Matters

Asking permission before safe local steps induces rubber-stamping fatigue so reviewers stop reading prompts—until an agent silently pushes broken commits, deletes user data, opens unintended pull requests, or overwrites external configs without a rollback plan.

## How to Apply

1. **Execute Two-Way Doors directly.** Run read-only inspection, local tests and linters, scoped local file edits, and local working-branch creation without asking for confirmation; state what you chose and why.
2. **Pause at every One-Way Door.** Require explicit user confirmation before any remote, destructive, or out-of-scope side effect: `git push`, creating or updating any pull request (including draft PRs), merging to main or protected branches, release tags, production deploys, destructive data deletion, outbound messages or API mutations, or overwriting files and configs outside the active workspace. Keep local `git commit` gated on explicit user request.
3. **Present a deterministic diff before crossing.** Show the exact command, target scope, affected records or files, and a concrete preview or diff—never ask for a blank-check "may I proceed?" without showing what will change.
4. **State the compensation path first.** Whenever a One-Way Door can be undone or mitigated (revert commit, backup path, soft delete, staged flag), name the exact rollback or compensation step alongside the confirmation prompt; if no rollback exists, label it `IRREVERSIBLE`.

## Red Flags

- Pausing to ask permission before running read-only searches, local test suites, or scoped edits on a working branch.
- Treating `git push`, draft PR creation, protected-branch merges, or overwriting home-directory configs as safe autonomous steps.
- Requesting approval with a vague summary ("ready to deploy / clean up?") instead of exact commands, targets, and a diff.
- Executing a destructive or external write without stating the rollback or compensation path.
