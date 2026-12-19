---
name: principle-fresh-independent-review
description: "Core review principle: separate implementation from verification by using a fresh, independent reviewer with zero shared assumptions. Use only when the user types /principle-fresh-independent-review."
disable-model-invocation: true
---

# Fresh Independent Review

## The Principle

The agent or author who writes production code, specs, or diagrams never approves its own work. Verification must come from a fresh, independent reviewer with zero shared implementation assumptions.

## Why It Matters

Authors carry blind spots from the exact mental model that produced any bug, omission, or edge-case oversight. Reusing the author's context turns code review into confirmation bias.

## How to Apply

1. Hand a fresh reviewer only the goal/spec, acceptance criteria, changed files, and verification commands.
2. Do not feed the author's self-written summary or rationale as proof; require the reviewer to inspect actual files and run real checks.
3. Require a binary `PASS` or `FAIL` verdict backed by concrete `file:line` citations and command output.
4. On `FAIL`, route specific defect findings back to the builder, then re-verify with a fresh review pass after edits.

## Red Flags

- The same session or subagent that authored the diff signs off on correctness.
- Reviewing a summary or patch description instead of the real files and runtime behavior.
- Reusing a stale reviewer context after non-trivial edits without re-running checks.
- Softening unresolved defects into "minor notes" on a `PASS`.
