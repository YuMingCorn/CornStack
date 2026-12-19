---
name: principle-diagnose-before-refactoring
description: "Core engineering principle: diagnose the root cause or structural boundary before editing, fixing the first place state goes wrong with the smallest safe diff. Use only when the user types /principle-diagnose-before-refactoring."
disable-model-invocation: true
---

# Diagnose Before Refactoring

## The Principle

Never refactor, rewrite, or apply speculative patches to code you have not first diagnosed to its root cause or structural boundary. Fix the first place state or ownership goes wrong, with the smallest safe diff.

## Why It Matters

Refactoring around symptoms masks the real defect, multiplies moving parts, and mixes behavior changes with structural churn—making regressions much harder to isolate and revert.

## How to Apply

1. Reproduce the failure or map the structural hotspot and dependency edges *before* changing code.
2. Trace backward from the symptom to the exact origin where an invariant or ownership boundary breaks.
3. State a falsifiable hypothesis and confirm it with a targeted probe, log, or failing test.
4. Keep bug fixes separate from structural refactors: land the minimal fix (or add characterization tests first), then verify.

## Red Flags

- "While I'm here, let me reorganize this whole module" in the middle of a bug fix.
- Stacking null checks, retries, or fallback hacks at call sites instead of fixing the broken producer.
- Restoring or deleting abstractions without mapping all callers and state invariants first.
- Trying three speculative edits at once without isolating what failed.
