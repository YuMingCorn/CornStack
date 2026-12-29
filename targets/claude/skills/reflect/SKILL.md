---
name: reflect
description: "Distills real development friction, repeated corrections, or high-cost bugs from the current session or diff into sanitized, reusable proposals routed to structural checks, principles, playbooks, or skills (read-only by default). Use only when the user types /reflect."
argument-hint: "[optional focus area, diff range, or lesson notes]"
disable-model-invocation: true
---

# Reflect (Distillation Meta-Loop)

Turn concrete friction from real engineering work into tight, reusable library improvements instead of ad-hoc prose. Read-only by default: propose changes first and edit files only after explicit user approval.

Optional input: `[focus area, commit/diff range, or raw lesson notes; default: current session and working tree diff]`. Reply in the user's language (default Traditional Chinese) while preserving canonical English technical terms.

## Core Discipline

1. **Strict intake bar:** Promote a lesson only if it **recurred >= 2 times** OR caused a **high-cost failure** (false green, data loss, infinite loop, security/privacy leak, broken release gate). Drop one-off quirks and framework-specific rules; keep those in the local project's own instructions.
2. **3-tier carrier priority (strongest first):**
   1. **Structural check (preferred):** deterministic check (`check.ps1`, linter, structural guardrail, CI check, or project test).
   2. **Leaf principle:** short, cross-task engineering judgment rule with zero dependencies.
   3. **Playbook or Skill (last resort):** multi-step workflow or specialized output contract that cannot live inside an existing flow.
3. **Cross-repo privacy boundary:**
   - **Outside `corn-stack`:** output a **sanitized**, copy-paste-ready proposal only. Replace local absolute paths, repo/company names, internal URLs, usernames, tokens, and proprietary domain identifiers with generic placeholders. Never write to another repo's `corn-stack` checkout.
   - **Inside `corn-stack`:** present the exact proposed diff plan and edit files only after explicit user approval.
4. **No sediment (ablate before keeping, escalate persistent prose):** Prefer tightening or deleting an existing rule over adding a new file. Run **A/B Context-File Ablation** on suspect rules against paired evals (`evals/`): flag zero-lift rules as **Sediment** for deletion, and whenever repeated prose emphasis (`>= 2` reminders) still fails to hold a behavior, forbid adding stronger prose and design a Tier-1 mechanical enforcement upgrade (**Defect Guard**: `check.ps1`, linter, structural guardrail, CI check, project test, or harness `PreToolUse` hook).

## Steps

### 1. Detect Context & Gather Raw Friction

- Determine whether the active workspace is the `corn-stack` source repo (has `plugin.json` with `"name": "corn-stack"`, `agents/`, `skills/`, and `build.ps1`) or an external project.
- Inspect the user's specified scope (or the current session history plus read-only `git status` / `git diff --stat` when inside a repo) to list every concrete stall, repeated correction, false green, workaround, or wasted round.
- **Done when:** each candidate lists the exact observed symptom and evidence (or is marked `user-reported` / `session-only`).

### 2. Filter, Ablate & Classify Every Candidate

Apply the intake bar, A/B Context-File Ablation, and 3-tier carrier priority to each candidate:

- **Reject** (list briefly with 1-line reason): one-off incident, project/framework-specific rule, or already enforced by an existing tool/default behavior.
- **Prune / Merge (A/B Context-File Ablation):** For any suspect, high-token, or overlapping rule, test marginal lift by dispatching a fresh read-only `corn-checker` to compare `A` (with the rule loaded) against `B` (with the single rule ablated from context) on the matching `evals/` case (or a fresh failure prompt when no eval exists yet):
  - **Zero marginal lift (`A == B`, or baseline `B` already passes):** mark as **Sediment** and propose deletion or compression.
  - **Persistent prose failure (`A` still fails, or the rule already required `>= 2` repeated text reminders):** forbid adding stronger prose; reclassify as `PROMOTE` to **Tier 1 (Mechanical Enforcement)** and propose a concrete deterministic **Defect Guard** (`check.ps1` rule, structural guardrail, linter rule, CI check, project test, or harness `PreToolUse` hook).
- **Promote**: assign exactly one primary carrier (`Check / Guardrail / Test / Hook`, `Principle`, `Playbook`, or `Skill`), state the **theme** (`Framing`, `Design`, `Implementation`, `Verification`, `Review`, `Orchestration`, or `Meta-Loop`), and explain why a stronger carrier does not fit.
- **Done when:** every candidate is classified as `PROMOTE`, `PRUNE / MERGE`, or `REJECT`, every suspect rule has an explicit ablation verdict (`LIFT`, `SEDIMENT`, or `ESCALATE TO MECHANICAL`), and zero private strings remain in cross-repo outputs.

### 3. Draft Sanitized Proposal (+ Paired Eval Case)

For each `PROMOTE` or `PRUNE / MERGE` item, produce:

- **Target carrier & minimal edit:** exact rule, script guard, test case, or deletion (keep prose tight; use positive phrasing and checkable completion criteria).
- **Root failure mode:** the specific defect or repeat correction it prevents (`>= 2 hits` or `high-cost`).
- **Generality check (no overfitting):** before presenting any proposal for `corn-stack` core, audit every rule and paired eval to replace source-repo directory layouts, language-specific syntax or APIs, and hardcoded CI or linter tool names with language-agnostic responsibilities and boundary concepts.
- **Paired eval sketch** (for prose rules, `Principle`, `Playbook`, or `Skill`): 1–2 concrete failure prompts with observable pass/fail criteria (saved under repo-root `evals/<name>.md` when applying inside `corn-stack`, excluded from installed bundles).
- **Negative-case proof** (for Tier-1 `Check / Guardrail / Test` promotions): specify a failing fixture or temporary mutation that proves the new deterministic check exits non-zero (RED) on the exact violation before turning GREEN.
- **Done when:** every promoted proposal passes both privacy sanitization and the generality check, and the user can copy-paste it into `corn-stack` as-is (external mode) or approve/reject each item one by one (in-repo mode).

### 4. Apply Only With Approval (In-Repo Mode Only)

- Outside `corn-stack`: stop after presenting the sanitized proposal.
- Inside `corn-stack`: wait for explicit approval before editing source files, updating docs/ADRs, rebuilding targets, or running verification checks.
- **Done when (in-repo after approval):** approved edits are applied, any new deterministic check or guardrail has a passing negative-case proof (or observed RED -> GREEN verification), affected docs (`README.md`, `README.zh-TW.md`, or relevant ADRs) are synced whenever capabilities or checks change, edited Markdown receives a concise prose-tightening pass, `targets/` is rebuilt via `build.ps1`, and `check.ps1` exits `0` (`PASS`).

## Output Format

1. **Context:** `external (sanitized proposal only)` or `in-repo (corn-stack — read-only until approved)`.
2. **Triage Table:** `Candidate | Evidence / Hits | Ablation (`LIFT` / `SEDIMENT` / `ESCALATE` / `N/A`) | Verdict (PROMOTE / PRUNE / REJECT) | Carrier & Theme | Why`.
3. **Ready-to-Apply Proposals:** compact fenced blocks for each `PROMOTE` / `PRUNE / MERGE` item (including the paired eval sketch for prose changes).
4. **Sanitization & Generality Check:** one line confirming private paths, names, URLs, and secrets were stripped and that promoted core rules do not overfit to source-repo folder names, language syntax, or concrete toolchains (or noting what to scrub manually if ambiguous).
