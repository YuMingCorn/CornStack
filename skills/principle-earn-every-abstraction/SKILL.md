---
name: principle-earn-every-abstraction
description: "Default to 'no' on new abstractions, config knobs, parallel paths, and clever constructs; require real callers, simpler invariants, or measured payoff to justify permanent maintenance tax. Use only when the user types /principle-earn-every-abstraction."
disable-model-invocation: true
---

# Earn Every Abstraction

Treat every new layer, public export, config option, and clever construct as permanent maintenance tax. The default answer is **no**—complexity must pay rent in real callers, simpler invariants, or measured gains.

- **Wait for real callers:** Reject **Speculative Generality** and single-user abstractions; extend an existing proven path rather than introducing a parallel one, and extract shared helpers only once concrete duplication earns it (Rule of Three).
- **Prefer boring over clever:** Write obvious, direct code that passes the ten-year midnight-debugging test; parenthesize or split ambiguous operator precedence, and keep every commit or patch atomic and **bisectable** (one purpose per change).
- **Decide instead of configuring:** Avoid pushing unresolved engineering choices onto users as new configuration knobs or tunables unless users genuinely have the context to choose.
- **Earned exceptions:** Accept added complexity only when driven by a concrete domain, concurrency, or hardware requirement, or a provable algorithmic complexity upgrade (such as `O(n^2)` to `O(n log n)`).
- **Red flags:** Wrappers or hooks with one implementation "for future flexibility," rewriting working code purely for aesthetics, or clever one-liners that need a paragraph to explain.
