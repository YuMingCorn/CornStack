---
name: principle-ground-in-source-truth
description: "Anchor every claim, symbol, diagram, and domain term in primary source code, active configs, git history, or official docs—never memory. Use only when the user types /principle-ground-in-source-truth."
disable-model-invocation: true
---

# Ground in Source Truth

Anchor every claim, symbol, API signature, diagram, and domain term in primary sources—actual source code (`path:line`), active configs, git history, or official docs—never memory, filenames, or second-hand summaries.

- **Inspect before citing:** Read the real implementation, schema, or spec before naming flags, versions, types, or call paths, and attach concrete evidence (`path:line` or primary URL).
- **Resolve drift:** When code and prose disagree, treat executable code and active config as ground truth and call out the documentation drift.
- **Label gaps explicitly:** Mark anything unverified or dynamically resolved as `inferred`, `guess`, or `? / runtime-bound`—never present guesswork as observed fact.
- **Red flags:** Guessing CLI flags or library options from memory, treating a grep hit as behavioral proof, or diagramming unread modules.
