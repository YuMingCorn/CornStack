---
name: principle-first-principles
description: "Reduce problems to irreducible, verifiable axioms and derive solutions up from those axioms alone instead of patching conventions. Use only when the user types /principle-first-principles."
disable-model-invocation: true
---

# Reason from First Principles

Strip conventions, analogies, and inherited workarounds down to irreducible **axioms**—verifiable facts of physics, code, platform guarantees, or hard user constraints that cannot be reduced further—and derive the solution up from those axioms alone.

- **Deconstruct assumptions:** Separate hard axioms (verified in primary sources or measurements) from optional conventions and unverified beliefs.
- **Rebuild upward:** Derive the simplest path from the verified axioms; if a dropped convention actually protects a hidden requirement, promote that requirement to an axiom and re-derive.
- **Two-Failure Premise Trap:** Whenever two fixes sharing one premise fail the same gate, stop patching immediately, write that premise down explicitly, and test the premise itself directly.
- **Red flags:** "Others do it this way," stacking a third workaround onto a failing premise, or treating an unchecked assumption as an immutable constraint.
