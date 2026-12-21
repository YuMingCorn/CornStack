# Work Item Contracts

Apply the matching contract to every Work Item in Phase 1 (briefing) and Phase 2 (execution).

## 1. Bug Contract

### Brief template (Phase 1)

```markdown
### WI-<n> [Bug]: <one-sentence symptom>
- **Evidence:** <OS / runtime / command / steps / raw error or traceback>
- **Suspected area:** <repo-relative path:line>
- **Depends on:** <None or WI-k>
```

### Mandatory engineering rules (Phase 2)

1. **Reproduce first:** Confirm the failure with a minimal executable probe or test before editing production code. Capture raw failing (`red`) output.
2. **Root cause only:** State the exact first invalid state (`path:line`). Never mask defects with superficial `try/except` blocks or silent fallbacks.
3. **Sibling Audit:** Search the repository for other occurrences of the same root-cause anti-pattern and fix every confirmed sibling site.
4. **Regression test:** Keep a minimal test that fails before the fix and passes after (`green`), asserting observable behavior rather than internal mocks.
5. **Gate check:** Explain why existing tests or CI missed the defect, and strengthen tests or CI checks when warranted.
6. **Verify and report:** Run lint, typecheck, and tests, then report the diff, sibling findings, gate explanation, and raw verification results.

---

## 2. Feature Contract

### Brief template (Phase 1)

```markdown
### WI-<n> [Feature]: <one-sentence capability>
- **Goal:** <user-visible outcome>
- **Scope and non-goals:** <what is included and explicitly excluded>
- **Acceptance criteria:** <concrete observable checks or tests>
- **Target area:** <repo-relative path:line>
- **Depends on:** <None or WI-k>
```

### Mandatory engineering rules (Phase 2)

1. **Lock scope and boundaries:** Confirm affected modules, public contracts, and explicit non-goals before writing code.
2. **Behavior-first tests:** Add tests covering the acceptance criteria and key edge cases that fail if the new behavior breaks and survive internal refactors.
3. **Smallest clean implementation:** Keep module boundaries explicit, avoid pass-through wrappers, and touch only files needed for the Work Item.
4. **Verify and report:** Run lint, typecheck, and tests, then summarize the diff, acceptance evidence, and any known limitations.

---

## 3. Improvement Contract

### Brief template (Phase 1)

```markdown
### WI-<n> [Improvement]: <one-sentence improvement>
- **Baseline:** <current pain point, measured metric, or structural issue>
- **Target outcome:** <observable improvement>
- **Safety net:** <existing tests or golden checks that must stay green>
- **Target area:** <repo-relative path:line>
- **Depends on:** <None or WI-k>
```

### Mandatory engineering rules (Phase 2)

1. **Capture baseline first:** Record the current state (timing, memory, error rate, LOC, or concrete structural flaw) before editing.
2. **Verify safety net:** Confirm existing behavior-preserving tests pass before refactoring. If coverage is missing on the touched boundary, add a behavior test first.
3. **Scoped change:** Improve the target without sneaking in unrelated behavioral changes.
4. **Before and after proof:** Re-run the same baseline check plus lint, typecheck, and full tests, then report the concrete before and after result.
