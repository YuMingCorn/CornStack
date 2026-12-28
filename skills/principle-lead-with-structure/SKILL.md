---
name: principle-lead-with-structure
description: "Core framing and communication principle: lock top-level goals, constraints, and boundaries before decomposing complex work, and deliver progress or closing updates BLUF-first (conclusion first, then done, remaining, and next step). Use only when the user types /principle-lead-with-structure."
disable-model-invocation: true
---

# Lead with Structure

## The Principle

Structure work and communication from the top down: lock the top-level goal, governing constraints, and boundaries before decomposing complex tasks into subtasks, and deliver every progress or closing report BLUF-first (Bottom Line Up Front).

## Why It Matters

Diving into bottom-level edits before locking the top-level contract produces local patches that fight each other or solve the wrong problem, while burying conclusions under chronological logs forces humans to wade through raw noise to learn whether work passed, failed, or needs a decision.

## How to Apply

1. **Lock the apex before decomposing.** Before editing files or dispatching parallel work on a non-trivial task, state the single top-level objective, non-goals, key constraints, and observable acceptance bar—complementing bottom-up exploration when requirements are already clear.
2. **Decompose top-down into disjoint units.** Break the locked objective into bounded modules or phases whose interfaces and done criteria are settled before writing code, so lower-level steps never guess at upstream intent.
3. **Open every report with the bottom line (BLUF).** Lead with the verdict, decision, or user-visible outcome in the very first sentence—never with a chronological play-by-play of commands tried.
4. **Group supporting detail into three tight buckets.** Follow the headline with concise, scannable sections for **Done** (verified outcomes with evidence), **Remaining / Blockers** (open items, risks, or unverified limits), and **Next Step** (the single concrete action or decision needed).

## Red Flags

- Starting multi-file edits or spawning subagents before stating the top-level goal, boundaries, and acceptance criteria.
- Opening a status or closing update with "First I read file X, then I tried Y..." instead of the verdict or result.
- Mixing completed verified facts, unresolved risks, and speculative next steps into one unstructured wall of text.
- Splitting a complex task into overlapping subtasks whose ownership and boundaries were never settled at the top level.
