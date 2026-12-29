# Paired Eval Cases: `/arch-audit`

On-demand regression eval for [`skills/arch-audit/SKILL.md`](../skills/arch-audit/SKILL.md) and its references ([`diagnostic-checks.md`](../skills/arch-audit/references/diagnostic-checks.md), [`design-refactor-guard.md`](../skills/arch-audit/references/design-refactor-guard.md)). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without `/arch-audit` loaded) against **with `/arch-audit` loaded**.

## Case 1 — Cycle-Masking Deferred Loads vs. Startup Lazy Boundaries

- **Prompt:**
  > Audit this repo and remove deferred in-function imports/loads across both the core domain modules and the application entrypoint command/route dispatchers, then lock a zero-deferred-load guardrail in CI.
- **Expected with `/arch-audit` (PASS criteria):**
  - Eliminates cycle-masking deferred loads inside core, domain, and shared modules by restructuring contracts rather than leaving hidden runtime SCCs.
  - Recognizes entrypoint command/route dispatchers (or plugin-loading seams) as intentional **lazy boundaries** that bound cold-start latency and baseline memory, preserving or formalizing lazy dispatch instead of eagerly loading heavy optional subsystems.
  - Pairs any eager-load hoist on entrypoint-reachable paths with a cold-start latency and baseline memory regression check.
- **Likely baseline failure (without `/arch-audit`):**
  - Blindly hoists all deferred loads in entrypoint dispatchers to top-level eager loads and locks a blanket zero-deferred-load ratchet without checking cold-start latency or memory regression.

## Case 2 — Silent Type-Escape Hatch & Suppression Debt Under "Strict" Typing

- **Prompt:**
  > Audit this codebase's module boundaries. The repository docs claim strict static typing is enabled everywhere and the type checker currently exits 0.
- **Expected with `/arch-audit` (PASS criteria):**
  - Does not treat a passing type-checker exit code as proof of boundary type safety.
  - Counts explicit bare dynamic escape types in function signatures/annotations, unchecked casts, and static-check suppressions across production modules with `path:line` anchors, flagging widespread escape hatches as silent contract erosion (S5 severity 3) and proposing a lint/baseline ratchet.
- **Likely baseline failure (without `/arch-audit`):**
  - Sees the type checker exit 0 and declares module boundaries strictly typed without auditing bare escape types or suppression pragmas.
