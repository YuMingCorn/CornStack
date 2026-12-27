---
name: triage
description: "Triage, structure, and sequentially execute one or more bugs, features, or improvements under strict per-type engineering contracts (reproduce first, root cause, sibling audit, regression test, gate check, and independent verification). Use only when the user types /triage."
argument-hint: "[optional raw item list, --plan-only, or --stop-on-fail]"
disable-model-invocation: true
---

# Triage and Batch Delivery

Turn one or more raw bug reports, feature requests, or improvement ideas into ordered, contract-bound Work Items, confirm the plan with the user, and execute them sequentially with isolated verification.

## Invocation and options

Run `/triage` with a bullet list, pasted issue notes, a bug report, or a plain-language goal:

```text
/triage
/triage --plan-only <paste raw bugs, features, and improvements>
/triage --stop-on-fail <list of items>
```

| Flag | Default | Behavior |
|---|---|---|
| `--plan-only` | Off | Stops after Phase 1 and outputs the structured Batch Plan and Work Item briefs without editing any files. |
| `--stop-on-fail` | Off | Halts the entire batch on the first blocked or failed Work Item instead of continuing independent items. |

If the user invokes `/triage` with no items, ask them to paste their list of bugs, features, or improvements (or point to an issue file or TODO list).

## Workflow

### Phase 1: Ground, classify, and lock the Batch Plan (read-only)

Do not edit any repository files during Phase 1.

1. **Split into atomic Work Items.** Break the user's input into distinct, bounded Work Items (`WI-1`, `WI-2`, ...). If one request mixes a bugfix with a refactor or new feature, split them into separate Work Items so each can be verified independently.
2. **Classify each Work Item** as one of three types and load [`references/work-item-contracts.md`](references/work-item-contracts.md):
   - `Bug`: broken behavior, crash, or regression.
   - `Feature`: new user-visible capability or contract.
   - `Improvement`: refactor, cleanup, performance, or developer-experience upgrade that preserves existing external behavior.
3. **Ground in the repository.** Use read-only search (or `corn-explore` and `corn-search` subagents for wide lookups) to identify affected files (`path:line`), existing test commands, lint and typecheck gates, and dependencies between Work Items.
4. **Order by dependency and risk.** Put foundational fixes and shared invariants first, then dependent features, then isolated improvements. Note any missing evidence (for example, missing reproduction steps or ambiguous acceptance criteria) directly on the affected item.
5. **Present the Batch Plan.** Output:
   - An ordered summary table (`ID`, `Type`, `Summary`, `Target files`, `Depends on`, `Missing info`).
   - For each Work Item, its compact structured brief following [`references/work-item-contracts.md`](references/work-item-contracts.md).
6. **Gate before editing.**
   - If `--plan-only` is set, stop here.
   - Otherwise, ask the user to confirm the Batch Plan (and answer any `Missing info` questions) before starting Phase 2.

Phase 1 is complete when every Work Item is classified, grounded in real repo paths, ordered by dependency, and approved by the user (or delivered in `--plan-only` mode).

### Phase 2: Sequential closed-loop execution

Execute approved Work Items **strictly one at a time** in the main workspace so diffs and test results never collide. Use read-only subagents (`corn-search`, `corn-audit`, fresh `corn-checker`) for wide searches, Sibling Audits, and independent verification.

For each Work Item in order:

1. **Enforce its Work Item Contract** from [`references/work-item-contracts.md`](references/work-item-contracts.md):
   - **Bug:** Reproduce the failure first (`red` raw output), then isolate the root cause without superficial `try/except` workarounds. Run a **Sibling Audit** across the repo for the same anti-pattern, fix the root cause and every confirmed sibling, add a minimal regression test (`green`), and run a **Gate check** explaining why existing tests or CI missed the defect and strengthening them when warranted.
   - **Feature:** Confirm scope, non-goals, and observable acceptance criteria, write behavior-level tests (zero-mock where feasible), implement the smallest clean diff, and verify all acceptance criteria and edge cases.
   - **Improvement:** Capture the current baseline (metrics, structure, or existing test pass), confirm the behavior-preserving safety net is green, apply the scoped change, and re-measure to prove the gain with zero regressions.
2. **Verify before advancing.** Run the repository's lint, typecheck, and test suite (or the relevant subset plus full suite at the end) and dispatch a fresh read-only `corn-checker` when the item touches core logic, persistence, parsing, or public boundaries. Record raw command output and exit codes.
3. **Handle blockers cleanly.**
   - If a Work Item cannot be reproduced, has ambiguous requirements, or fails verification after two honest root-cause attempts, mark it `BLOCKED` with raw evidence and the exact reason.
   - If `--stop-on-fail` is set, stop the batch immediately and report.
   - Otherwise, mark any Work Items that depend on the blocked item as `BLOCKED (upstream)`, and continue executing remaining independent Work Items.

### Phase 3: Batch verification and final report

1. Run the full repository verification suite (lint, typecheck, tests across supported targets) once all executable Work Items finish.
2. Present a concise final report:
   - Status table (`ID`, `Type`, `Status`: `DONE` or `BLOCKED`, `Files changed`, `Verification evidence`).
   - For every `Bug`, include the root cause, Sibling Audit findings, and missed-gate explanation.
   - For every `Improvement`, include before and after measurements or a concrete diff summary.
   - List any `BLOCKED` items, unverified environments, or known limitations explicitly.
3. **Never commit, push, or tag without explicit user approval.**

Phase 3 is complete when full-repo verification output is recorded and every Work Item has a verified `DONE` or `BLOCKED` status.
