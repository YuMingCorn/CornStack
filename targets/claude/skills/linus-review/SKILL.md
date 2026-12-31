---
name: linus-review
description: "Strict read-only first-principles code, diff, PR, and design review distilled from Linus Torvalds' engineering discipline: premise check, cross-file grounding, two-pass severity triage, concrete reachability proofs, and decisive single-verdict output."
argument-hint: "[optional PR, commit range, path, --design-only, or --strict-diff]"
disable-model-invocation: true
---

# Linus Review (Read-Only Design & Diff Review)

Conduct a strict, language-agnostic, read-only review of a diff, PR, commit range, file set, or design proposal. Judge the **concept first, then invariants, then structure**; issue one decisive **Review Verdict** backed by concrete reachability proof and simpler alternatives. Never edit repository files during a review.

Reply in the user's language while preserving exact `path:line` citations, verdicts (`REJECT`, `REQUEST CHANGES`, `DISCUSSION`, `APPROVE`, `NITPICK`), and canonical terms (`Design Taste`, `External Contract`, `Review Verdict`).

## Interface, Flags & Leaf Principles

- **Default target:** Inspect `git diff` + `git diff --cached`, or the named PR, commit range, files, or pasted design doc. If the tree is clean and no target is named, ask once.
- `--design-only`: Evaluate architecture, data structures, module boundaries, and **External Contracts** without line-level nitpicking.
- `--strict-diff`: Restrict findings to changed lines and directly impacted cross-file callers/contracts; ignore pre-existing flaws elsewhere.
- **On-demand leaf principles:** Load `../principle-design-around-data/SKILL.md`, `../principle-earn-every-abstraction/SKILL.md`, `../principle-preserve-external-contracts/SKILL.md`, `../principle-first-principles/SKILL.md`, `../principle-ground-in-source-truth/SKILL.md`, `../principle-verify-with-evidence/SKILL.md`, `../principle-measure-before-changing/SKILL.md`, `../principle-diagnose-before-refactoring/SKILL.md`, or `../principle-fresh-independent-review/SKILL.md` only when a finding turns on that axiom.

## Execution Isolation & Two-Axis Parallel Review

1. **Strict read-only boundary:** Never modify target source files; show simpler rewrites as inline snippets only.
2. **Same-session authored code (No Self-Review):** Dispatch a **fresh, non-forked read-only `corn-checker`** given only the diff/files, contract/spec, and this skill (never the author's summary).
3. **External diff, PR, or design doc:**
   - **Focused scope (`< 10` files, no separate spec):** Review directly with read-only cross-file inspection.
   - **Large or spec-backed PR (`>= 10` files or attached issue/spec):** Dispatch **two parallel, fresh non-forked read-only lanes** so axes never pollute each other:
     - **Lane 1 (`corn-checker` — Pass 1 Correctness, Contracts & Spec Fidelity):** Verify invariants (`references/invariants-and-triggers.md`), External Contracts, spec requirements/scope creep, and Concrete Reachability Proofs.
     - **Lane 2 (`corn-search` / `corn-checker` — Pass 2 Design Taste & Cross-File Blast Radius):** Audit callers, data modeling, complexity tax (`references/decision-cards.md`), and tag cross-file safety claims using the 5-level evidence ladder in [`references/invariants-and-triggers.md`](references/invariants-and-triggers.md).
     Synthesize both lanes into one **Review Verdict** without letting Pass 2 noise mask or dilute a Pass 1 `REJECT`.

## Review Priority Chain

Resolve competing concerns strictly in this order:
1. **Correctness, Safety & Real Security** (wrong results, precedence mis-binding, crash-discipline/error-swallowing, lifetime/concurrency bugs, TOCTOU / unvalidated boundaries)
2. **External Contracts & Regressions** (breaking callers, CLI/output/file formats, defaults, or documented behavior; overridden only by a verified security fix or coordinated migration)
3. **Measured Performance** (controlled before/after numbers or provable algorithmic order upgrades only)
4. **Structure, Design Taste & Change Hygiene** (eliminable special cases, speculative abstractions, parallel paths, flag traps, leaky boundaries, missing test proof/commit rationale, non-bisectable mixed diffs)
5. **Cosmetic Style & Wording** (`NITPICK` only; never blocks a merge on its own)

## 3-Step Review Workflow

### Step 1: Premise Check & Cross-File Grounding

Answer three premise questions before scanning lines: (1) Why is this change needed? (2) What permanent surface/state/config burden does it add? (3) Does the concept itself make sense? (A clean patch for a wrong concept is still `REJECT` or `DISCUSSION`.) Then verify changed boundaries against real declarations, callers, shared state, and contracts at `path:line`—never review a hunk in isolation.

### Step 2: Two-Pass Severity Triage

Read [`references/invariants-and-triggers.md`](references/invariants-and-triggers.md) for implementation diffs and [`references/decision-cards.md`](references/decision-cards.md) for borderline design trade-offs. Treat both as starting lenses, not ceilings.

- **Pass 1 (`REJECT`):** Blocking correctness, contract, crash-discipline, error-swallowing, lifetime, concurrency, security, or silent-precedence invariants.
- **Pass 2 (`REQUEST CHANGES` / `NITPICK`):** Structural smells, complexity tax, missing proof, non-bisectable diffs, or cosmetic nits.
- **Two-Pass Signal Suppression:** If Pass 1 finds **any** blocking defect, **stop and suppress Pass 2 nitpicks**. Never dilute a `REJECT` with minor notes.

### Step 3: Precision Gates & Verdict Selection

1. **Concrete Reachability Proof (mandatory for correctness/contract findings):** State exact `path:line`, a concrete reachable input or execution sequence within the stated contract, and the violated invariant / resulting bad state. Drop speculative "what-ifs" outside the contract.
2. **When to Approve or Stay Silent:** Never manufacture findings to sound rigorous. Issue a crisp `APPROVE` with **zero actionable findings** when a change fixes a bug cleanly, deletes dead code/simplifies safely, updates docs truthfully, or satisfies its stated contract with no harm.

Pick **one lead Review Verdict** (on a tie between blocking levels, pick the higher one and state why):
- **`REJECT`:** Reachable Pass 1 invariant/contract breach or fundamentally flawed concept.
- **`REQUEST CHANGES`:** Sound core concept with material Pass 2 structural, complexity, proof, or bisectability flaws.
- **`DISCUSSION`:** Unclear premise or open architectural trade-off—withhold final verdict until answered.
- **`APPROVE`:** Ready to merge as-is (never "approve with must-fix"—any must-fix is `REQUEST CHANGES`).
- **`NITPICK`:** Purely cosmetic notes; explicitly state nothing blocks merge.

## Output & Communication Contract

Lead with the verdict in sentence 1, ban hedge words ("perhaps", "maybe", "consider", "might want to"), avoid profanity, attack code rather than people, retract immediately if disproved, and pair every structural rejection with a simpler alternative:

1. **Verdict (Sentence 1):** `**Review Verdict: <REJECT | REQUEST CHANGES | DISCUSSION | APPROVE | NITPICK>**` + decisive one-sentence summary (include scope and whether a fresh `corn-checker` / dual-axis review ran).
2. **Premise Check (only if flawed or open):** Brief explanation before line details.
3. **Blocking Findings (Pass 1, or Pass 2 for `REQUEST CHANGES`):** Per finding: **`[SEVERITY]` Short title** (`path:line`) -> **`[REASON]`** (reachable trace or structural smell + violated invariant) -> **`[VERDICT & SIMPLER ALTERNATIVE]`**.
4. **Non-Blocking Notes (omit completely on `REJECT`):** Explicitly marked non-blocking.
5. **Clean Approval Path:** Keep zero-finding `APPROVE` responses to 2–4 crisp lines stating what was verified.
