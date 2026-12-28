---
name: explain-back
description: "Read-only pre-merge comprehension gate that restates complex or winding code changes in plain language (data flow, core invariants, design trade-offs, edge cases, and explicit fragility points) to expose Comprehension Debt before approval. Use only when the user types /explain-back."
argument-hint: "[optional diff range, target files, or PR]"
disable-model-invocation: true
---

# Explain-Back Gate

Verify real human and reviewer comprehension before merging complex, winding, or hard-to-follow changes. Strictly read-only: inspect the diff and surrounding code, explain how it actually works in plain language, and surface every spot that resists a clean explanation.

Optional input: `[diff range, target files, or PR; default: current working-tree diff or latest commit]`. Reply in the user's language while preserving canonical technical symbols and `path:line` anchors.

## Core Discipline

1. **Plain language over jargon:** Describe concrete inputs, state transitions, and observable effects. Unpack domain terms instead of hiding complexity behind abstract buzzwords or pasting symbol lists.
2. **Ground every claim in code:** Read the actual modified files and their immediate callers/callees (`path:line`). Never infer behavior from commit messages, PR descriptions, or filenames alone.
3. **Expose Comprehension Debt honestly:** Treat any branch, invariant, ordering assumption, or failure path you cannot explain smoothly from the code as a first-class finding—never smooth over ambiguity to manufacture a `CLEAR` verdict.
4. **Stay strictly read-only:** Do not edit files, commit, or push during an explain-back pass.

## Steps

### 1. Scope & Inspect Ground Truth

- Identify the exact diff or file set (user argument, `git diff`, or `git show HEAD` if working tree is clean).
- Read the changed hunks plus surrounding callers, state definitions, and error handlers needed to trace real execution end to end.
- **Done when:** every modified behavior path is traced to concrete `path:line` locations (or explicitly marked uninspected with the reason).

### 2. Run Conceptual Inquiry (5-Part Plain-Language Walkthrough)

Draft each section concisely without jargon stuffing:

1. **Data Flow:** Trace one real input from entry through transformation, state writes, and final output (`path:line`).
2. **Core Invariants:** List what must remain true before, during, and after the change, noting whether each invariant is mechanically enforced (type, check, lock, test) or merely assumed by convention.
3. **Design Trade-Offs:** State what this design optimizes for, what alternative was rejected, and what becomes harder or riskier later.
4. **Edge Cases & Failure Modes:** Walk through boundary inputs, partial failures, retries, concurrency/ordering, or empty/malformed state and state what the code *actually* does (not what it hopes to do).
5. **Unexplained / Fragile Points:** List every spot that could not be explained cleanly in plain words—implicit coupling, hidden side effects, magic fallbacks, untested branches, or assumptions relying on distant callers.

- **Done when:** all 5 sections are grounded in `path:line` evidence and zero fuzzy areas are glossed over.

### 3. Issue Binary Gate Verdict

- **`CLEAR`:** Every changed path, invariant, and failure mode is explained cleanly in plain language with zero unresolved fragility points.
- **`GAPS FOUND`:** One or more paths resist plain-language explanation, rely on unenforced invariants, or hide unverified edge-case behavior. State the exact questions, simplifications, or verification probes required before merging.

## Output Format

1. **Verdict & Bottom Line:** `CLEAR` or `GAPS FOUND` plus one-sentence summary of comprehension risk and diff scope.
2. **Plain-Language Walkthrough:** the 5 sections above (`Data Flow`, `Core Invariants`, `Design Trade-Offs`, `Edge Cases & Failure Modes`, `Unexplained / Fragile Points`), each anchored with `path:line`.
3. **Follow-Up Actions (when `GAPS FOUND`):** numbered list of exact clarifications, simplifications, or tests needed to retire the comprehension debt before merge.
