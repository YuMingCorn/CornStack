# ADR 0002: Standalone Principle Skills, Role Model Setup, and Plugin Distribution

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

Three design tensions emerged as `corn-stack` matured across Antigravity, Claude Code, and Codex:

1. **Repeated core rules:** Verification, independent review, measurement, diagnosis, behavior-first testing, and source-truth grounding were repeated or buried inside `corn-mode` and individual skills instead of living as reusable, progressively disclosed units.
2. **Model selection vs. cost/quota control:** `corn-stack` deliberately avoids versioned model slugs in `agents/*.md` and `corn-mode`, yet users still want a simple way to tune cost vs. reasoning strength across harnesses without editing repo files.
3. **Distribution drift:** Maintaining manual home-directory copy/sync scripts (`deploy.ps1`, `backup.ps1`) alongside plugin manifests (`plugin.json`, `.claude-plugin/marketplace.json`) and generated Codex targets (`targets/`) created two competing installation paths.

## Decision

1. **Extract 6 standalone `skills/principle-*` leaf skills:** Borrow `pstack`'s progressive-disclosure principle discipline by packaging each core engineering axiom (`principle-verify-with-evidence`, `principle-fresh-independent-review`, `principle-measure-before-changing`, `principle-diagnose-before-refactoring`, `principle-test-behavior-not-mocks`, `principle-ground-in-source-truth`) as a crisp, pure leaf skill.
2. **Keep 7 specialized `corn-*` role agents, versionless defaults, and `/setup-corn-stack`:** Retain the 7 focused subagent roles prefixed with `corn-` to prevent flat-namespace collisions across Antigravity CLI, Codex (`~/.codex/agents/`), and manual Claude Code installs. Group them into Lightweight (`corn-explore`, `corn-audit`, `corn-worker`), Mainline (`corn-search`, `corn-web-research`, `corn-builder`), and Review (`corn-checker`) with `inherit` as the built-in default. Provide an optional `/setup-corn-stack` skill to write an idempotent per-role budget config (`~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md`) using only versionless tiers or confirmed host models.
3. **Remove `deploy.ps1` and `backup.ps1` in favor of plugin distribution + `build.ps1` (`targets/`):** Use native plugin manifests (`plugin.json` for Antigravity, `.claude-plugin/marketplace.json` for Claude Code) and `build.ps1` -> `targets/` (for Codex / generated outputs) as the canonical distribution pipeline.

## Why

- **Progressive disclosure:** Principles can be loaded on demand by Playbooks or invoked directly by users without bloating every prompt.
- **Longevity without rigidity:** Keeping the 7 role agents and versionless defaults avoids model-slug rot while `/setup-corn-stack` gives users ergonomic `small` / `medium` / `large` budget control.
- **Single source of truth for distribution:** Removing `deploy.ps1` and `backup.ps1` eliminates bi-directional home-directory sync ambiguity and leaves `build.ps1` + `check.ps1` as the clean build and verification pipeline.

## Considered Options

- **Inline principles into `corn-mode` and every playbook:** Rejected; duplicates prose and prevents standalone `/principle-*` invocation.
- **Pin concrete model slugs in `agents/*.md` or collapse the 7 roles:** Rejected; versioned slugs go stale, and distinct read-only (`corn-explore`, `corn-search`, `corn-audit`, `corn-web-research`, `corn-checker`) vs. write (`corn-worker`, `corn-builder`) roles enforce tool and review boundaries.
- **Keep `deploy.ps1` / `backup.ps1` alongside plugin manifests:** Rejected; two sync paths encourage editing installed copies and drifting from the repo.

## Consequences

- **Positive:** Modular leaf principles, optional user-level model budget tuning without repo edits, and a simpler build/check/plugin workflow.
- **Negative / Trade-offs:** Local contributors install via plugin links or generated `targets/` rather than one-off copy scripts, and `README.md` / `README.zh-TW.md` / `check.ps1` must track the updated skill count and script inventory.

## Amendments

- **2026-12-28:** Expanded the leaf principle set from the initial 6 to 9 by adding `principle-proportional-agent-steering`, `principle-gate-irreversible-actions`, and `principle-lead-with-structure` under the same pure-leaf constraints (no subdirectories, no cross-skill links, `disable-model-invocation: true`). `check.ps1` enforced section-scoped `## Principles Index` title parity in `skills/corn-mode/SKILL.md` and per-layer counts across manifests and bilingual READMEs. The 7 `corn-*` role agents and versionless `inherit` default remained unchanged.
- **2026-12-29 ([ADR 0005](0005-zero-python-lean-core.md)):** Demoted `/first-principle` to leaf `principle-first-principles`, removed `principle-proportional-agent-steering` (keeping 9 leaf principles at `pstack`-style density), and removed brittle per-layer skill count checks from `check.ps1`, manifests, and bilingual READMEs while keeping `## Principles Index` title parity enforced.
- **2026-12-31:** Expanded the leaf principle set from 9 to 12 by distilling three first-principles design axioms (`principle-design-around-data`, `principle-earn-every-abstraction`, and `principle-preserve-external-contracts`) from the decomposed `/linus-review` skill under the same pure-leaf constraints (no subdirectories, no cross-skill links, `disable-model-invocation: true`, and compact `pstack`-style density).
