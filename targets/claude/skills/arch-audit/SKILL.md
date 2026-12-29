---
name: arch-audit
description: "Language-agnostic software architecture health audit, deterministic hotspot ranking, boundary design, safe refactoring, and continuous CI guardrails (S1-S8 with Ratchet, expiring waivers, and ADR triggers). Use only when the user types /arch-audit."
argument-hint: "[optional path or question]"
disable-model-invocation: true
---

# Architecture Health Audit (Language-Agnostic, S1–S8)

Diagnose structural health, rank real **Hotspots** with a reproducible scoring rubric, design encapsulated **Module** boundaries, verify safe incremental refactoring, and sustain **Architecture Fitness Functions** against architectural drift.

## Natural-Language Interface (No Mandatory Flags)

Just describe what you need in plain language (for example: "做一次完整架構健檢", "找出 `src/` 的循環依賴與死碼", "查最近常一起改卻分散在不同資料夾的檔案", or "幫我把架構邊界規則與 Ratchet / Waiver 寫進 CI"). The agent maps your request to the matching S1–S8 modules automatically.

- If neither target scope nor goal is stated, default to auditing the current workspace root (read-only through Phase 3), state that scope explicitly, and proceed instead of blocking on a question.
- **Default output location**: keep baseline snapshots and audit reports in scratch/temp and present a concise summary in chat; write to `docs/arch-audit/` in the target repo only if the user asks to save them.

## Nine Core Principles

1. **Measure before changing; re-measure with the same method afterward.**
2. **Keep read-only diagnosis strictly separate from code-modifying actions.**
3. **Rank relatively within the repo; absolute thresholds are only team conventions.**
4. **Hotspot = problem severity x change frequency; rarely touched ugly code has low priority.**
5. **Preserve observable behavior during refactoring; build a Safety Net before touching code.**
6. **Take small, reversible steps—one change kind at a time (move, rename, split, delete separately).**
7. **Shape structure around real change patterns, not textbook templates.**
8. **Automate any rule a machine can check (with Ratchet & expiring waivers) instead of relying on human memory.**
9. **Back every finding with reproducible evidence (`path:line`, command output, or metrics); choose ecosystem tools per language.**

## S1–S8 Module Router & Governance Cadence

Load only the reference file(s) needed for the requested scope:

| Module | Answers | Cadence | Reference & Tooling |
|---|---|---|---|
| **S1 Inventory & Reachability** | What exists? What is unreachable dead code or a junk-drawer module? | Periodic / optional PR unused-export check | [`references/diagnostic-checks.md`](references/diagnostic-checks.md) (read-only) |
| **S2 Dependency Structure** | Which direction do dependencies flow? Any cycles, reverse `I` violations, or DSM crossings? | **PR-gate CI** | [`references/diagnostic-checks.md`](references/diagnostic-checks.md) (+ optional architecture diagram) |
| **S3 Complexity & Responsibility** | Where is cyclomatic complexity or `LCOM4` high? Which units mix concerns? | Hybrid (Ratchet complexity cap in CI; `LCOM4` periodic) | [`references/diagnostic-checks.md`](references/diagnostic-checks.md) |
| **S4 Evolutionary Coupling** | Which files always change together? How wide is change dispersion? | **Scheduled trend** (weekly/monthly baseline diff) | Native `git log` + [`references/diagnostic-checks.md`](references/diagnostic-checks.md) |
| **S5 Implicit Coupling** | Which dependencies are hidden (shared mutable state, config reads, magic strings, order assumptions)? | Periodic / triggered diagnosis | [`references/diagnostic-checks.md`](references/diagnostic-checks.md) |
| **S6 Boundary Design** | How should modules be sliced, encapsulated (public surface), and recorded in ADRs? | Milestone / design review | [`references/design-refactor-guard.md`](references/design-refactor-guard.md) (+ optional architecture diagram) |
| **S7 Safe Refactoring** | How do we reach the target structure without breaking behavior? | On-demand refactoring wave | [`references/design-refactor-guard.md`](references/design-refactor-guard.md) + static test-suite audit + independent verification |
| **S8 Architecture Guardrails** | How do we encode boundaries, Ratchet baselines, and expiring waivers as CI Fitness Functions? | **PR-gate CI core** | [`references/design-refactor-guard.md`](references/design-refactor-guard.md) |

**Re-audit triggers (re-run Phase 0–3 when any fires):** a new top-level module/service is added, scheduled S4 reports regression, a waiver expires without removal, an incident exposes unexpected cross-module coupling, or an ADR alters dependency direction.

## Cross-Language S4 Measurement (Native Git Log Analysis)

Measure evolutionary coupling in any Git repo directly with native `git log` and shell aggregation (no bundled script required):

- **Churn & commit stream**: run `git -C "<repo_path>" log -M --since="180 days ago" -n 500 --numstat --format="COMMIT %H %an %ae %s"` (adjust `--since` / `-n` or use `<ref>..HEAD` for post-refactor windows). Exclude non-structural noise (`**/tests/**`, `*.md`, lockfiles, generated/build outputs) via Git pathspecs (e.g., `':!**/tests/**' ':!*.md' ':!package-lock.json'`) or shell filtering *before* computing metrics.
- **Rename-aware history**: pass `-M` on multi-file `git log` scans so renames unify across commits newest-to-oldest, and use `git -C "<repo_path>" log --follow --numstat` when tracing an individual hotspot file's full lineage (flag deleted paths as `exists: false`).
- **Co-change pairs & dispersion**: drop bulk commits touching `> 30` analyzed files (report excluded count explicitly). Group remaining commits' file sets to find **co-change pairs** (`>= 3` co-changes and `>= 30%` coupling), map paths to logical **Modules** (subpackage prefix map or consistent directory depth), and record `avg_modules_per_commit` plus untruncated `cross_module_coupled_pairs`.
- **Author & bugfix counts**: summarize distinct commit authors (`%an`/`%ae`) and bugfix commit counts (subjects matching `fix`, `bug`, `hotfix`, or `revert`) per module to surface knowledge silos and defect-prone hotspots.
- **Baseline comparison**: save the Phase 0 S4 parameters (window/ref, exact exclusions, module mapping) and metrics to `<scratch>/arch-baseline.md` (or `.json`); in Phase 6 or scheduled follow-ups, re-run with identical scope and exclusions (or `<post-refactor-tag>..HEAD`) to verify deltas apples-to-apples.

## Subagent Execution Lanes

- **Phase 1–3 (read-only diagnosis & S6 design)**:
  - **`>= 30` source files**: dispatch 3 parallel read-only lanes — Lane A (`corn-search`: S1 reachability + S2 dependency graph/cycles), Lane B (`corn-search`: S3 complexity/LCOM4 + S5 implicit coupling/escape hatches), Lane C (`corn-explore` or lead: S4 native `git log` churn, co-change pairs, and author/bugfix counts).
  - **`< 30` source files**: dispatch 1 `corn-search` lane for S1–S3/S5 alongside the S4 `git log` scan.
- **Phase 4–6 (S7 refactoring + S8 guardrails, after explicit approval)**: execute each single-kind batch via `corn-builder` and verify with a fresh read-only `corn-checker`.

## Companion Checks & Practices

- **Visualizing S2 dependency graphs or S6 current -> target boundaries**: render an optional architecture diagram (falling back to pure-text Mermaid if diagram tooling is absent).
- **Verifying the S7 Safety Net before refactoring**: run a static test-suite audit on the test suite to reject mocked-SUT slop, then verify every refactoring batch with independent verification (at minimum a fresh read-only reviewer running real checks).
- **Removing zero-value pass-through layers (S3/S6)**: apply dead-code pruning to remove pass-through wrappers that add no boundary value.

## Default Execution Boundary (Phase 0–6)

Follow this execution boundary across all runs:
1. **Default stop after Phase 3**: run Phase 0 (baseline checklist + S4 snapshot), Phase 1 (read-only S1–S5), Phase 2 (deterministic Hotspot ranking), and Phase 3 (S6 target structure + ADR triggers + phased migration plan), then **pause for explicit user approval**.
2. **Never edit production code or CI files** until the user approves the migration plan (or explicitly asks to refactor end-to-end).
3. After Phase 4 (S7) and Phase 5 (S8), run Phase 6 verification against the Phase 0 baseline using the 4 stop conditions (including post-refactor S4 window handling) in [`references/design-refactor-guard.md`](references/design-refactor-guard.md).
