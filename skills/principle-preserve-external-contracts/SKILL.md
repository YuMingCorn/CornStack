---
name: principle-preserve-external-contracts
description: "Protect every observable External Contract—public APIs, CLI flags, output and file formats, defaults, and documented behavior—while rewriting internals freely. Use only when the user types /principle-preserve-external-contracts."
disable-model-invocation: true
---

# Preserve External Contracts

Treat every observable **External Contract**—public interfaces, CLI flags, output or file schemas, defaults, error semantics, and documented promises—as a permanent commitment to unseen consumers (**Hyrum's Law**). Rewrite internals freely; protect external boundaries fiercely.

- **Audit callers across boundaries:** Before altering any exported signature, default, format, or error contract, inspect all declarations, callers, docs, and dependent scripts—the burden of proof rests on the changer.
- **Never ship silent regressions:** Treat breaking previously working setups or documented behavior as a hard defect regardless of how clean the new internals look; reject aesthetic interface churn.
- **Cross-file parity:** Keep declarations, implementations, caller assumptions, and error conventions consistent across module boundaries so interfaces never lie to downstream code.
- **Narrow breaking exceptions:** Alter an external contract only to fix a verified security vulnerability or via an explicitly coordinated, documented migration path with caller updates.
- **Red flags:** Renaming fields or changing default output formats without checking parsers, introducing undocumented breaking semantics inside a refactor, or returning errors callers cannot act on.
