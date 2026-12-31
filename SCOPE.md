# Scope and Explicit Negative Scope

`corn-stack` is a lean, zero-Python, 4-layer (`Mode -> Playbooks -> Skills -> Principles`) library of reusable skills, principles, and role-based subagents for Antigravity CLI, Claude Code, and Codex.

This document records what belongs in `corn-stack` and which mechanisms from adjacent ecosystems are **deliberately out of scope** so future sessions, contributors, and `/reflect` proposals do not re-litigate settled boundaries.

## Intake Bar

A new skill, playbook, principle, or rule earns its place only when all four hold:

1. **Recurring, distinct failure mode:** Solves a real engineering failure that repeats across repos and does not overlap an existing skill or playbook.
2. **Fits the 4-layer one-way hierarchy:** `Mode -> Playbooks -> Skills -> Principles`, with `SKILL.md` + optional `references/` for skills and zero subdirectories or cross-skill links for leaf `principle-*` skills.
3. **Zero-Python lean core:** Pure natural-language workflows backed by native shell, `git`, Mermaid, and target-repo tooling (zero `.py` files or bundled runtime scripts under `skills/`). Repo-root maintenance scripts (`build.ps1`, `check.ps1`) stay ASCII-only PowerShell.
4. **Verified lift:** Passes `check.ps1` and proves measurable improvement over default model behavior via paired `evals/` (no prose sediment; keep leaf `principle-*` count bounded at `<= 12`, replacing rather than expanding).

## Explicit Negative Scope (Deliberately Excluded)

| Excluded Mechanism | Why `corn-stack` Rejects It |
|---|---|
| **Bundled runtime scripts or background daemons inside `skills/`** | Creates cross-OS Python/Node/Bun version fragility and breaks zero-dependency plugin distribution. Target-repo native tools and root `.ps1` validators cover deterministic checks. |
| **Pinned versioned model slugs or cross-vendor review arenas** | Versioned slugs rot immediately and fail across harnesses (e.g., Antigravity vs Claude Code vs Codex). `agents/*.md` stay versionless (`inherit`); users opt into local overrides via `/setup-corn-stack`. |
| **Monolithic single-role subagent or 20+ fragmented playbooks** | Collapsing the 7 `corn-*` roles breaks read-only vs write tool isolation; sprawling playbooks inflate router size and overlap intent boundaries. |
| **Unattended `git push`, auto-opened ready PRs, or `wip:` auto-commits** | Violates `Gate Irreversible Actions` (One-Way Door approval with diff and rollback path) and explicit user consent before commits. |
| **Model-invoked skills or sibling `Skill`-tool cross-calls** | All skills enforce `disable-model-invocation: true` (and Codex `allow_implicit_invocation: false`) for zero ambient context tax. Cross-layer composition uses direct file reads from `Mode` and `Playbooks`. |
| **Mandatory external issue-tracker state machines or CDN HTML reports** | `corn-stack` works standalone in any repo with zero tracker setup, and emits portable Mermaid Markdown (plus optional local CLI `.svg`/`.png`) without external CDN or HTML viewer baggage. |
| **Blanket ban on structured question pickers** | Finite option menus (`/setup-corn-stack`, `/corn-help`, `/lexicon` constraint rounds) benefit from native pickers with plain-text fallbacks; open-ended drilling (`/drill-with-docs`) stays conversational. |
