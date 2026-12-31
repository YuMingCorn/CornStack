# Prompts worth copying

Swap in real paths, goals, and checks.

## Understand & Explore

- `/lexicon <fuzzy request, draft prompt, topic, or path>` — map grounded practitioner terms, show novice-to-practitioner phrasing, narrow constraints in one frontier round, and craft an engineering, learning, or deep-research prompt.
- `/drill-with-docs <question or path>` — trace a mechanism point-to-line-to-plane into a living concept doc.
- `/create-diagram --type suite <path>` — generate source-grounded Mermaid architecture/flow/sequence views with `corn-checker` review.
- `/arch-audit <path>` — rank `git log` hotspots, cycles, and boundary drift (read-only through Phase 3).
- `/corn-mode investigate why <symptom> without changing code yet; report path:line evidence and root-cause hypotheses.`

## Build & Fix

- `/corn-mode build <feature>. Observable done check: <test or behavior>. Stop before committing.`
- `/corn-mode fix <symptom>. Repro first, fix root cause and siblings, add Defect Guard and Revert Proof.`
- `/corn-mode --guard-only <commit or path>` — verify an existing fix and add a permanent Defect Guard + Revert Proof.
- `/corn-mode --from-history` — mine recent commits for unguarded bugfixes and harden confirmed targets.
- `/corn-mode triage these items and deliver sequentially: <list>.` (or `--plan-only` / `--stop-on-fail`).

## Verify & Guard

- `/linus-review <PR, commit range, or path>` — strict read-only first-principles code/diff/design review (add `--design-only` for RFCs or `--strict-diff` for changed lines only).
- `/verify <target>` — run the risk-based release gate (Pre-Ship Parity, test audit, adversarial probes, dogfooding).
- `/verify --test-audit <tests_dir>` — audit test files for mock-slop, spies, and tautologies using the Two-Edit Bar.
- `/verify --adversarial <target>` — zero-trust black-box E2E probes + 0-bug Hell-Mode Round 2.
- `/verify --dogfood --init` — scaffold `<project-skills>/verify-<app>/` (then `--run` or `--maintain` to catch Silent Degradation).
- `/structural-guard <path or goal>` — set up or evolve blocking AST/linter rules with `valid`/`invalid` tests and Ratchet baselines.

## Optimize & Docs

- `/forge speed <target>` — profile, attack order-of-magnitude bottlenecks, and prove speedup with before/after measurements.
- `/forge memory <target>` — profile allocations/RSS and cut memory with measured before/after proof (`prune`, `props`, `prove`, or `all` also available).
- `/doc-write <file or PR>` — write or tighten docs/README/PR description grounded in repo truth (or `--drift-audit` / `--unslop-only`).

## Handoff & Meta-Loop

- `/corn-mode pause safely and build a live VCS/PR/CI handoff ledger.`
- `/corn-mode resume this branch from live git state and list the exact next step.`
- `/reflect <diff or session focus>` — distill repeated friction into Tier-1 checks or A/B-ablated rules (read-only proposal first).
- `/setup-corn-stack` — configure per-role model tiers and reasoning effort across the 7 `corn-*` subagents.
