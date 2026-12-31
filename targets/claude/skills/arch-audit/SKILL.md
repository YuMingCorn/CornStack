---
name: arch-audit
description: "Language-agnostic software architecture health audit, deterministic hotspot ranking, boundary design, safe refactoring, and continuous CI guardrails (S1-S8 with Ratchet, expiring waivers, and ADR triggers)."
argument-hint: "[optional path or question]"
disable-model-invocation: true
---

# Architecture Health Audit (Language-Agnostic, S1–S8)

Diagnose structural health, rank real **Hotspots** (`Severity x Change Frequency`, relatively within the repo), design encapsulated **Module** boundaries, verify safe incremental refactoring, and sustain **Architecture Fitness Functions** against drift.

## Natural-Language Interface & Core Boundaries

Describe what you need in plain language (for example: "做一次完整架構健檢", "找出 `src/` 的循環依賴與死碼", "查最近常一起改卻分散在不同資料夾的檔案", or "把架構邊界與 Ratchet / Waiver 寫進 CI"). The agent routes to the matching S1–S8 modules automatically.

- **Default scope & output:** If scope is omitted, audit the workspace root (read-only through Phase 3), state the scope, and proceed without blocking. Keep snapshots and reports in scratch/temp and summarize concisely in chat; write to `docs/arch-audit/` only if requested.
- **Leaf principles applied:** Load `../principle-measure-before-changing/SKILL.md`, `../principle-diagnose-before-refactoring/SKILL.md`, `../principle-preserve-external-contracts/SKILL.md`, and `../principle-verify-with-evidence/SKILL.md` on demand. Rank relatively within the repo, take single-kind reversible refactoring steps, shape boundaries around real change patterns, and automate machine-checkable rules with Ratchet and expiring waivers.

## S1–S8 Module Router & Governance Cadence

Load only the reference file(s) needed for the requested scope:

| Module | Answers | Cadence | Reference & Tooling |
|---|---|---|---|
| **S1 Inventory & Reachability** | What exists? What is unreachable dead code or a junk-drawer module? | Periodic / optional PR unused-export check | [`references/diagnostic-checks.md`](references/diagnostic-checks.md) (read-only) |
| **S2 Dependency Structure** | Dependency direction, cycles, reverse `I` violations, DSM crossings? | **PR-gate CI** | [`references/diagnostic-checks.md`](references/diagnostic-checks.md) (+ optional diagram) |
| **S3 Complexity & Responsibility** | High cyclomatic complexity, `LCOM4 > 1`, or mixed concerns? | Hybrid (Ratchet complexity cap in CI; `LCOM4` periodic) | [`references/diagnostic-checks.md`](references/diagnostic-checks.md) |
| **S4 Evolutionary Coupling** | Co-change pairs, Shotgun Surgery dispersion, author/bugfix silos? | **Scheduled trend** (weekly/monthly baseline diff) | Native `git log` in [`references/diagnostic-checks.md`](references/diagnostic-checks.md) |
| **S5 Implicit Coupling** | Hidden shared state, config reads, magic strings, type-escape hatches? | Periodic / triggered diagnosis | [`references/diagnostic-checks.md`](references/diagnostic-checks.md) |
| **S6 Boundary Design** | Module slicing, public surface encapsulation, and ADR triggers? | Milestone / design review | [`references/design-refactor-guard.md`](references/design-refactor-guard.md) (+ optional diagram) |
| **S7 Safe Refactoring** | Behavior-preserving incremental migration with a verified Safety Net? | On-demand refactoring wave | [`references/design-refactor-guard.md`](references/design-refactor-guard.md) + test audit + verification |
| **S8 Architecture Guardrails** | CI Fitness Functions, Ratchet baselines, and expiring waivers? | **PR-gate CI core** | [`references/design-refactor-guard.md`](references/design-refactor-guard.md) |

**Re-audit triggers:** a new top-level module/service is added, scheduled S4 regresses, a waiver expires without removal, an incident exposes unexpected cross-module coupling, or an ADR alters dependency direction.

## Subagent Execution Lanes

- **Phase 1–3 (read-only diagnosis & S6 design):**
  - **`>= 30` source files:** dispatch 3 parallel read-only lanes writing compact findings to isolated temp notes (pass file pointers to synthesis rather than raw dumps) — Lane A (`corn-search`: S1 reachability + S2 cycles/DSM), Lane B (`corn-search`: S3 complexity/LCOM4 + S5 implicit coupling/escape hatches), Lane C (`corn-explore`: S4 native `git log` churn, co-change pairs, and author/bugfix counts).
  - **`< 30` source files:** dispatch 1 `corn-search` lane for S1–S3/S5 alongside the S4 `git log` scan.
- **Phase 4–6 (S7 refactoring + S8 guardrails, after explicit approval):** execute each single-kind batch via a fresh `corn-builder` and verify with a fresh non-forked `corn-checker`.

## Default Execution Boundary (Phase 0–6)

1. **Default stop after Phase 3:** run Phase 0 (baseline checklist + S4 snapshot), Phase 1 (read-only S1–S5), Phase 2 (deterministic Hotspot ranking), and Phase 3 (S6 target structure + ADR triggers + phased migration plan), then **pause for explicit user approval**.
2. **Never edit production code or CI files** until the user approves the migration plan (or explicitly asks to refactor end-to-end).
3. Before S7 edits, audit the test suite to reject mocked-SUT slop and prune zero-value pass-through wrappers where S3/S6 warrants it; after Phase 4 (S7) and Phase 5 (S8), run Phase 6 verification against the Phase 0 baseline using the 4 stop conditions in [`references/design-refactor-guard.md`](references/design-refactor-guard.md).
