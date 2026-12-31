# ADR 0005: Zero-Python Lean Core (`v0.6.0` Consolidation)

- **Status:** Accepted
- **Date:** 2026-12-29

## Context

By `v0.5.x`, `corn-stack` had accumulated bundled Python helpers (`render_diagram.py`, `git_hotspots.py`, `audit_test_slop.py`) and a `tests/` suite, overlapping verification skills (`/test-slop-audit`, `/adversarial-qa`, `/dogfood`, `playbooks/verify.md`), thin 1:1 playbooks (`playbooks/arch-audit.md`), niche or redundant skills (`/harness-audit`, `/fix-and-guard`, `/triage`, `/canary-pilot`, `/explain-back`, `/first-principle`), tool-locked guardrails (`/ast-grep-guard`), and brittle count-parity sync rules across manifests, READMEs, and `docs/roadmap.md`. Maintaining Python runtime helpers, duplicate intent boundaries, and hardcoded inventory counts slowed iteration without proportional lift over modern frontier models.

## Decision

1. **Zero-Python natural-language skills:** Remove `render_diagram.py`, `git_hotspots.py`, `audit_test_slop.py`, and `tests/` in favor of native shell, `git`, Mermaid, and tool-adaptive workflows inside natural-language skills. Supersedes [ADR 0003](0003-self-contained-diagram-viewer.md).
2. **One intent = one canonical home:**
   - Consolidate `/test-slop-audit`, `/adversarial-qa`, and `/dogfood` into `/verify`, and delete `playbooks/verify.md` and `playbooks/arch-audit.md` (eliminating 1:1 thin wrappers).
   - Absorb `/fix-and-guard` into `playbooks/bugfix.md`, `/triage` into `playbooks/triage.md`, and `/canary-pilot` + `/explain-back` into `playbooks/build.md`.
   - Remove the niche `/harness-audit` skill.
3. **Tool-adaptive `/structural-guard`:** Replace hardcoded `/ast-grep-guard` with **Rule Ratchet** methodology that discovers the target repository's existing linters/checkers first and defaults to `ast-grep` when structural AST matching is needed, without embedding brittle syntax boilerplate.
4. **Compact `pstack`-style Principles + future `learning` layer hook:** Demote `/first-principle` to leaf `principle-first-principles`, remove `principle-proportional-agent-steering`, tighten all 9 principles to `pstack`-style density, and keep `/lexicon` and `/drill-with-docs` cleanly decoupled so a future `learning` mode can compose them without layer refactoring.
5. **Low-friction sync hygiene:** Remove hardcoded per-layer skill counts from manifests and `README*.md`, delete stale `docs/roadmap.md` and `docs/diagrams/`, and slim `check.ps1` down to structural invariants only (manifest validity, Codex `openai.yaml` metadata, layer boundaries, and link integrity).

## Why

- **Zero runtime fragility:** Eliminating bundled Python scripts removes cross-OS interpreter assumptions, script maintenance, and test-harness drag from a prompt library.
- **Sharper routing and lower context cost:** Collapsing overlapping skills and 1:1 wrappers removes trigger ambiguity and keeps each active skill distinct.
- **Tool and language neutrality:** Discovering repo-native enforcement before falling back to `ast-grep` avoids imposing one external CLI everywhere.
- **Sustainable maintenance:** Enforcing structural invariants without hardcoded counts or stale roadmaps prevents mechanical churn during future evolutions.

## Considered Options

- **Keep Python scripts behind `uv` wrappers and grow `tests/`:** Rejected; maintains unnecessary runtime dependencies and duplicates capabilities models now execute directly with native `git`, shell, and target-project tools.
- **Keep separate `/test-slop-audit`, `/adversarial-qa`, and `/dogfood` skills under `playbooks/verify.md`:** Rejected; overlapping verification triggers fragmented user entry points and bloated context loading.

## Consequences

- **Positive:** Leaner skill catalog, zero Python script maintenance, clearer `Mode -> Playbook -> Skill -> Principle` separation, and lower documentation sync friction.
- **Negative / Trade-offs:** `/create-diagram` no longer emits the self-contained HTML **Diagram Viewer** or **Diagram Guide** from ADR 0003; hotspot, test-slop, and structural checks rely on repo-native tools and agent execution rather than bundled deterministic Python scripts; `check.ps1` no longer verifies a local `tests/` suite.

## Amendments

- **2026-12-31:** Added read-only `/linus-review`, expanded leaf principles from 9 to 12 (see [ADR 0002](0002-principles-and-role-model-setup.md)), and overhauled `/lexicon` with framing architectures, cognitive lenses, a Phrasing Bridge, and draft-prompt upgrades while preserving the Zero-Python core and strict one-way layer boundaries.
