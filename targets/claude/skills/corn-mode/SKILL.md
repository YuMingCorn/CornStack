---
name: corn-mode
description: "Single-entry intent router for corn-stack (Mode -> Playbooks -> Skills -> Principles), coordinating build, bugfix, triage, code review, verification, architecture audits, structural guards, diagramming, docs, optimization, and reflection."
argument-hint: "[describe what you want in plain language]"
disable-model-invocation: true
---

# Corn Mode

Single entrypoint and intent router for `corn-stack` (`/corn-stack:corn-mode` in plugins, `/corn-mode` standalone, or `$corn-mode` in Codex). Match the first fitting row below, read only that playbook or skill directly (never via a `Skill` tool), copy multi-step playbook steps into the checklist tool (`update_steps` in Antigravity), and enforce the rules below across every subagent. If no task is given, ask what to work on.

---

## Intent & Playbook Router

Check top to bottom and load only what fires. Between chained stages (e.g., explore -> build -> verify), apply phase-boundary hygiene per [`playbooks/handoff.md`](playbooks/handoff.md).

| User Intent / Task Shape | Route To | Primary Roles |
|---|---|---|
| **Verify / test-slop audit / adversarial QA / dogfooding（驗證、假綠稽核、黑箱壓測）** | `../verify/SKILL.md` | `corn-checker`, `corn-audit`, fresh Breaker |
| **Review code, diff, PR, or design（程式碼、Diff、PR 或設計審查）** | `../linus-review/SKILL.md` | `corn-search`, fresh `corn-checker` (dual-axis if large/spec) |
| **Audit architecture / hotspots / cycles / CI guardrails（架構健檢、熱點與重構）** | `../arch-audit/SKILL.md` | parallel `corn-search`/`corn-explore`, `corn-builder`, `corn-checker` |
| **Author or evolve AST/linter structural rules & Ratchet（結構規則、配對測試與 Ratchet）** | `../structural-guard/SKILL.md` | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Visualize codebase / draw arch, deps, flow, seq, ERD, state, class（軟體視覺化畫圖）** | `../create-diagram/SKILL.md` | `corn-explore`/`corn-search`, fresh `corn-checker` |
| **Map domain vocabulary, practitioner framing & elevate prompts（術語查證、口語轉專業與 Prompt）** | `../lexicon/SKILL.md` | `corn-explore`/`corn-search`, `corn-web-research` |
| **Drill point-to-line-to-plane with living concept docs（追問探索與活文件）** | `../drill-with-docs/SKILL.md` | `corn-explore`/`corn-search`, `corn-web-research` |
| **Write, rewrite, unslop, or drift-audit docs, READMEs, RFCs, PRs（技術文件與去 AI 味）** | `../doc-write/SKILL.md` | `corn-explore` (grounding), lead |
| **Triage and deliver multiple bugs, features, or improvements（多任務批次整理與逐項交付）** | [`playbooks/triage.md`](playbooks/triage.md) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Build a feature / spec-to-code / Canary Batch preflight（功能開發或 Canary 預檢）** | [`playbooks/build.md`](playbooks/build.md) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Fix a bug / Defect Guard & Revert Proof（修錯、`--guard-only` / `--from-history`）** | [`playbooks/bugfix.md`](playbooks/bugfix.md) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Pause, resume, phase-boundary hygiene, or clean up branches/worktrees（交接、續跑與清理）** | [`playbooks/handoff.md`](playbooks/handoff.md) | `corn-explore` (read-only), lead |
| **General multi-step delivery or mixed batch（一般多步驟交付）** | [`playbooks/build.md`](playbooks/build.md) (or [`playbooks/triage.md`](playbooks/triage.md) for >= 2 items) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Extreme speedup / memory cut / prune LOC / property tests / proofs（極致優化）** | `../forge/SKILL.md` -> `../verify/SKILL.md` | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Distill friction into checks/rules via blinded A/B ablation（經驗回流與盲測消融）** | `../reflect/SKILL.md` | lead (read-only proposal) |
| **Configure per-role model tiers / reasoning effort（設定角色模型與推理預算）** | `../setup-corn-stack/SKILL.md` | lead (interactive setup) |
| **Get help with setup, picking a skill/playbook, or fixing a run（查詢用法、選 skill 或排錯）** | `../corn-help/SKILL.md` | lead (read-only guide) |

---

## Principles Index

Load a leaf principle on demand when its trigger fires:

| Principle | Leaf Skill | When to Load |
|---|---|---|
| **Verify with Evidence** | `../principle-verify-with-evidence/SKILL.md` | Claiming any pass, fix, or benchmark (raw output/exit code/diff required). |
| **Fresh Independent Review** | `../principle-fresh-independent-review/SKILL.md` | Approving code, fixes, or diagrams (fresh non-forked `corn-checker` / Breaker). |
| **Test Behavior, Not Mocks** | `../principle-test-behavior-not-mocks/SKILL.md` | Writing or auditing tests (Two-Edit Bar; reject mocked-SUT and tautologies). |
| **Diagnose Before Refactoring** | `../principle-diagnose-before-refactoring/SKILL.md` | Fixing bugs or restructuring (trace first bad state & boundaries before editing). |
| **Measure Before Changing** | `../principle-measure-before-changing/SKILL.md` | Optimizing perf/memory or refactoring (reproducible before/after baseline). |
| **Ground in Source Truth** | `../principle-ground-in-source-truth/SKILL.md` | Making code, config, git, diagram, or term claims (primary source over memory). |
| **Reason from First Principles** | `../principle-first-principles/SKILL.md` | Challenging a design premise or after 2 failed fix attempts on one assumption. |
| **Gate Irreversible Actions** | `../principle-gate-irreversible-actions/SKILL.md` | Crossing One-Way Doors (`git push`, any PR, protected merge, delete, external writes). |
| **Lead with Structure** | `../principle-lead-with-structure/SKILL.md` | Scoping complex work top-down or opening progress/closing reports BLUF-first. |
| **Design Around Data** | `../principle-design-around-data/SKILL.md` | Reshaping data/ownership so special cases vanish instead of piling on flags. |
| **Earn Every Abstraction** | `../principle-earn-every-abstraction/SKILL.md` | Proposing a new abstraction, knob, or parallel path (default "no" without payoff). |
| **Preserve External Contracts** | `../principle-preserve-external-contracts/SKILL.md` | Changing code with public APIs, CLI flags, formats, defaults, or documented contracts. |

---

## Reply Contract

- Lead with the verdict or result, replying in the user's language (preserving canonical English terms).
- Cite a `principle-*` skill only when reading its leaf `SKILL.md` changed a non-obvious decision (skip ritual roll-calls).
- Back every claim with raw evidence or an explicit label (`measured`, `inferred`, or `guess`).
- Report explicit Exit Criteria and list unverified/out-of-scope items plainly (`UNVERIFIED` never softens into `PASS`); never hand the human a check you can run yourself.

---

## Subagent Dispatch & Harness Strategy

Read [`references/harness-adapter.md`](references/harness-adapter.md) before dispatching subagents, resolving `/setup-corn-stack` overrides, or running parallel isolated worktrees.

- **Direct-file composition only:** Never call a harness `Skill` tool to chain sibling skills; read routed `playbooks/*.md`, `../<skill>/SKILL.md`, and `../principle-*/SKILL.md` directly.
- **Versionless by default:** Never pin versioned model slugs in prompts or configs; default to `inherit` and honor local overrides per [`references/harness-adapter.md`](references/harness-adapter.md).
- **Mandatory worker contract:** Start every `corn-builder`, `corn-worker`, `corn-checker`, or Breaker kickoff with `Read <abs-path-to-corn-mode-dir>/worker.md first.` followed by the goal, scope, and exact completion criterion.
- **Coordinator-first & pointer-only exploration:** Keep the lead thread on planning, dispatch, diff/evidence audits, and concise reports; delegate bulk exploration (to temp notes passed as file pointers), scoped edits, and verification out of the lead window.
- **Non-Forked Fresh Context:** Launch retries, fix rounds, `corn-checker`, and Breakers in a fresh, non-forked context (zero inherited parent assumptions). Reuse an active subagent only when it holds expensive workspace state.
- **Isolate parallel writes & Gate One-Way Doors:** Give parallel subagents read-only scopes or separate scratch dirs/worktrees; run reversible local Two-Way Doors directly and stop/return `BLOCKED` at every One-Way Door with a deterministic diff and rollback path unless authorized.
