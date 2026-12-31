# ADR 0004: Distillation Meta-Loop (`/reflect`), Paired Evals, and 7-Theme Roadmap

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

`corn-stack` has a hardened 4-layer skill architecture (ADR 0001), 6 leaf principles and 7 role agents (ADR 0002), self-contained diagram viewers (ADR 0003), and zero-mock CLI tests under `tests/`. However, it lacked a disciplined **Meta-Loop** for turning real development friction into library improvements without accumulating stale prose (`sediment`), leaking private project details into this public repo, or bloating installed plugin bundles.

## Decision

1. **Standalone read-only `/reflect` skill:** Provide `skills/reflect/SKILL.md` as the single entry point for distilling a finished session or diff into structured proposals (`Script / check.ps1 / tests/`, `Principle`, `Playbook`, or `Skill`). It never modifies files without explicit user approval.
2. **Strict 3-tier carrier routing & intake bar:** Only promote lessons that occurred **>= 2 times** or represent a **high-cost failure mode**, routed in strict priority order:
   1. Mechanical invariant -> bundled script (`--strict`), `check.ps1` rule, or zero-mock test in `tests/`.
   2. Cross-task engineering judgment -> `skills/principle-*/SKILL.md`.
   3. Multi-step workflow or specialized output -> `skills/corn-mode/playbooks/*.md` or standalone `skills/<name>/SKILL.md`.
3. **Strictly language-agnostic public core:** `corn-stack` contains only cross-project, language-agnostic skills and principles. Framework- or repo-specific rules stay in each project's own `AGENTS.md` or local skills.
4. **Cross-repo privacy boundary:** When `/reflect` runs outside `corn-stack`, it emits only a **sanitized** copy-paste-ready proposal (stripping local paths, internal names, URLs, and secrets) and never writes to a `corn-stack` checkout. Direct edits (after approval) happen only when invoked inside `corn-stack`.
5. **Flat `skills/<name>/` layout + 7-theme `docs/roadmap.md`:** Keep `skills/` flat for Agent Skills compatibility and ADR 0001; track the 7 conceptual themes and backlog waves in `docs/roadmap.md`.
6. **Lightweight paired evals in repo-root `evals/`:** Store 1 to 2 real failure prompts with observable pass/fail criteria per prose-heavy skill in `evals/<skill-name>.md`, executed on-demand by a fresh `checker`. Because `evals/` sits outside `skills/`, it is excluded from `targets/` and installed plugin bundles while still covered by `check.ps1` link validation.
7. **Event-driven pruning cadence:** Review any skill or principle for compression or deletion when (a) a paired eval shows no lift over baseline, (b) two skills overlap on the same trigger, or (c) cutting a minor/major release.

## Why

- **Quality over count:** A strict intake bar and carrier priority prevent prompt sprawl and keep `corn-stack` focused on proven failure modes.
- **Public-repo safety:** Sanitized cross-repo output prevents accidental leaks of private codebases, paths, or credentials.
- **Lean installed bundles:** Repo-root `evals/` lets contributors verify prose skills without inflating context or disk footprint for end users.
- **No stagnant rules:** Event-driven pruning keeps every line earning its context and cognitive load.

## Consequences

- **Positive:** Repeatable `Capture -> Distill -> Verify -> Prune` loop aligned with `pstack`'s `encode-lessons-in-structure` discipline; safe cross-repo usage; clear 7-theme roadmap.
- **Negative / Trade-offs:** Lessons from outside repos require one manual copy-paste into `corn-stack`, and prose skill evals rely on on-demand `checker` runs rather than automated LLM CI calls inside `check.ps1`.

## Amendments

- **2026-12-28:** Synced baseline inventory context to 9 leaf principles, 5 playbooks, and 16 standalone skills (26 skills total including `corn-mode`). Extended `/reflect` with an explicit A/B **Context-File Ablation** step against `evals/` so zero-lift prose is flagged as **Sediment** and persistent prose failures (`>= 2` repeated reminders) must be escalated to Tier-1 mechanical enforcement (**Defect Guard**). Hardened `check.ps1` with section-scoped `## Principles Index` title parity and per-layer count parity across `plugin.json`, `.claude-plugin/marketplace.json`, `README.md`, and `README.zh-TW.md`.
- **2026-12-29 ([ADR 0005](0005-zero-python-lean-core.md)):** Removed bundled Python scripts, the repo-root `tests/` suite, `docs/roadmap.md`, and brittle per-layer count parity checks from `check.ps1`. Tier-1 mechanical promotions in `/reflect` now target `check.ps1`, repo-native linters, `/structural-guard`, CI checks, project tests, or host hooks, and on-demand eval runs dispatch `corn-checker`.
