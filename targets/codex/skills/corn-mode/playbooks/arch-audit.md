# Playbook: Architecture Health Audit (Phase 0–6)

Use when diagnosing architectural health, ranking **Hotspots** (`problem severity x change frequency`), designing cleaner **Module** boundaries, safely refactoring, or encoding **Architecture Fitness Functions** in CI.

Read `../../arch-audit/SKILL.md` in full before starting. Keep reports and baselines in scratch/temp by default; write to `docs/arch-audit/` only if the user asks.

## Phases

1. **Phase 0 — Prepare & Baseline (read-only).**
   - Confirm target scope, all **Entry Points** (main, CLI, API, tests, jobs, external consumers), and current **Safety Net** status.
   - Count source files in scope and capture the S4 evolutionary baseline with `uv run --no-project python -I "<arch-audit-dir>/scripts/git_hotspots.py" "<repo>" --json "<scratch>/arch-baseline.json"` (if Python is absent, run native `git log --numstat` fallback and note the approximation).
2. **Phase 1 — Read-Only Diagnosis (S1–S5, adaptive parallelism).**
   - Strictly read-only: zero code edits. Load `../../arch-audit/references/diagnostic-checks.md`.
   - **Medium/large scope (>= 30 source files):** dispatch 3 parallel read-only subagent lanes:
     - Lane A (`search`): **S1** Inventory & Reachability + **S2** Dependency Structure (`Ca`/`Ce`/`I`, cycles, DSM violations)
     - Lane B (`search`): **S3** Complexity & Responsibility (`cyclomatic`, `LCOM4`, god modules) + **S5** Implicit Coupling
     - Lane C (main or `explore`): **S4** Evolutionary Coupling (`git_hotspots.py` output + co-change pairs)
   - **Small scope (< 30 source files):** run 1 read-only `search` subagent covering S1+S2+S3+S5 alongside S4 `git_hotspots.py`.
3. **Phase 2 — Synthesize Hotspots.**
   - Rank findings relatively by `problem severity x change frequency x blast radius`; deprioritize ugly modules that rarely change.
   - Cross-link S4 co-change pairs with S2/S5 to expose wrong boundaries and hidden coupling.
4. **Phase 3 — Boundary Design (S6, still read-only) & Approval Gate.**
   - Read `../../arch-audit/references/design-refactor-guard.md` (S6).
   - Produce target structure (optionally visualize S2/S6 via `../../arch-diagram/SKILL.md`), `Current -> Target` mapping table, and a phased migration plan.
   - **Mandatory stop by default:** present Phase 0–3 findings and the migration plan, then **pause for explicit user approval** before any code or CI edits (proceed only if the user already explicitly requested end-to-end refactoring).
5. **Phase 4 — Safe Refactoring (S7, after approval).**
   - Audit the existing Safety Net first via `../../test-slop-audit/SKILL.md`; add characterization tests if coverage is missing or mocked.
   - Dispatch `builder` (`inherit`) with `worker.md` in small, single-kind batches (canonical order: delete dead code -> break cycles -> converge implicit coupling -> split large units -> move to new boundaries; optionally pair with `../../forge/SKILL.md` `prune` for zero-value pass-through layers).
   - Verify every batch via [`verify.md`](verify.md) (at minimum a fresh `checker`).
6. **Phase 5 — Architecture Guardrails (S8).**
   - Encode S6 boundaries, cycle bans, and complexity caps as automated CI checks with one-line rationale and an explicit exception registry. Verify CI checks pass on the current tree.
7. **Phase 6 — Re-Measure & Stop Check.**
   - Re-run Phase 1 diagnostics with the exact same method (`git_hotspots.py --compare "<scratch>/arch-baseline.json"` + S1/S2/S3 checks) and verify all 4 stop conditions (zero cycles/reverse violations, top Hotspots resolved or explicitly accepted, lower change dispersion vs. baseline, CI guardrails active). If unmet, loop back to Phase 2.

## Done when

- Default read-only run: Phase 0–3 evidence, Hotspot ranking, and S6 migration plan are delivered and awaiting approval.
- Full refactoring run: all 4 stop conditions are verified by a fresh read-only `checker` against the Phase 0 baseline.
