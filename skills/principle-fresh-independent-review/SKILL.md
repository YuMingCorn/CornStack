---
name: principle-fresh-independent-review
description: "Require a fresh, read-only verifier with zero shared implementation assumptions to inspect real artifacts and raw evidence. Use only when the user types /principle-fresh-independent-review."
disable-model-invocation: true
---

# Fresh Independent Review

The author or agent that writes code, tests, specs, or diagrams never approves its own work. Dispatch a fresh, read-only verifier with zero shared implementation assumptions against the real built artifact and raw evidence.

- **Isolate context:** Give the reviewer only the goal/spec, acceptance criteria, changed files, and verification commands—never the author's self-written summary as proof.
- **Binary gate:** Require direct file/artifact inspection, real check execution, and a strict `PASS` or `FAIL` verdict backed by `file:line` citations and verbatim output.
- **On `FAIL`:** Route exact defect findings back to the builder, then dispatch a fresh review pass after edits rather than reusing stale reviewer context.
- **Red flags:** Self-signing your own diff, reviewing summaries instead of real files/runtime behavior, or downgrading unresolved defects into "minor notes" on a `PASS`.
