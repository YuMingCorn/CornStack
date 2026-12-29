---
name: principle-diagnose-before-refactoring
description: "Trace defects to the first invalid state and map module boundaries before editing; fix root causes with the smallest clean diff. Use only when the user types /principle-diagnose-before-refactoring."
disable-model-invocation: true
---

# Diagnose Before Refactoring

Never patch or restructure code before isolating the root cause or structural boundary. Trace every defect backward to the first invalid state (`path:line`), audit sibling call sites, and fix the origin with the smallest clean diff.

- **Bug fixes:** Reproduce the failure, state a falsifiable hypothesis, confirm the origin with a targeted probe or failing test, and check siblings sharing the broken invariant before editing.
- **Structural refactors:** Map module boundaries, callers, and ownership contracts (and ensure behavior-preserving tests exist) before moving code; keep bug fixes separate from structural churn.
- **No bandages:** Fix the broken producer or invariant rather than stacking call-site null checks, retries, or superficial `try/except` fallbacks.
- **Red flags:** Reorganizing a module mid-fix, trying multiple speculative edits at once, or deleting abstractions without mapping all callers first.
