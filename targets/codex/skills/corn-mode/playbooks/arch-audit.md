# Playbook: Architecture Health Audit (Orchestration)

Follow `../../arch-audit/SKILL.md` for scope, S1–S8 modules, baseline scripts, and default Phase 3 stop boundary. This playbook only defines subagent lane dispatch and handoffs.

## Subagent Lanes & Handoffs

1. **Phase 0–1 (Read-only S1–S5):** run `git_hotspots.py` per `../../arch-audit/SKILL.md`, then load `../../arch-audit/references/diagnostic-checks.md`:
   - **>= 30 source files:** dispatch 3 parallel read-only lanes (`corn-search` Lane A: S1+S2; `corn-search` Lane B: S3+S5; main/`corn-explore` Lane C: S4 co-change pairs), each writing scratch output only to its own unique temp path.
   - **< 30 source files:** dispatch 1 read-only `corn-search` subagent (S1+S2+S3+S5) alongside S4.
2. **Phase 2–3 (Hotspot ranking & S6 design, still read-only):** load `../../arch-audit/references/design-refactor-guard.md` (optionally visualize S2/S6 via `../../create-diagram/SKILL.md`). Deliver Phase 0–3 findings and the migration plan, then pause for approval unless the user already requested end-to-end refactoring.
3. **Phase 4–6 (S7 refactoring, S8 CI guardrails, re-measure — after approval):**
   - Audit the safety net first via `../../test-slop-audit/SKILL.md`.
   - Dispatch `corn-builder` (`inherit`) with `worker.md` in small, single-kind batches (optionally pair with `../../forge/SKILL.md` `prune` for zero-value pass-through layers).
   - Verify each batch and the Phase 6 re-measurement (`git_hotspots.py --compare`) via [`verify.md`](verify.md) (at minimum a fresh `corn-checker`).

## Done when

- Default read-only run: Phase 0–3 evidence, Hotspot ranking, and S6 migration plan delivered.
- Full refactoring run: all 4 stop conditions in `../../arch-audit/references/design-refactor-guard.md` verified by a fresh `corn-checker`.
