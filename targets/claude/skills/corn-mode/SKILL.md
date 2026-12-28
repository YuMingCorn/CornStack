---
name: corn-mode
description: "Single-entry intent router for corn-stack (Mode -> Playbooks -> Skills -> Principles), coordinating verification, architecture and harness audits, diagramming, domain exploration, doc writing, triage, optimization, and reflection. Use only when the user types /corn-mode or /corn-stack:corn-mode."
argument-hint: "[describe what you want in plain language]"
disable-model-invocation: true
---

# Corn Mode

Single entrypoint and intent router for `corn-stack` (`/corn-stack:corn-mode` in plugin installs, `/corn-mode` standalone, or `$corn-mode` in Codex). Read the user's request, match the first fitting row below, load only that playbook or skill, copy multi-step playbook steps into the checklist tool (`update_steps` in Antigravity) before executing, and enforce the rules below across every subagent.

All arguments are optional: describe what you want in plain natural language, or invoke with no arguments and ask the user what they want to work on.

---

## Intent & Playbook Router

Check top to bottom and load only what fires. When a task chains multiple intents (for example: analyze principles -> build -> verify), run them in order with an explicit handoff between stages.

| User Intent / Task Shape | Route To | Primary Roles |
|---|---|---|
| **Analyze principles / break down fundamentals / question assumptions（分析原理、拆解本質）** | `../first-principle/SKILL.md` (`/first-principle`) | `corn-search`, `corn-web-research` (read-only) |
| **Audit test suite for AI mock-slop only（只掃假綠測試／mock 灌水）** | `../test-slop-audit/SKILL.md` (`/test-slop-audit`) | `corn-audit` / `corn-checker` (read-only) |
| **Verify code / release gate / black-box adversarial QA（完整程式碼驗證與黑箱壓測）** | [`playbooks/verify.md`](playbooks/verify.md) + `../test-slop-audit/SKILL.md` + `../adversarial-qa/SKILL.md` | `corn-checker`, `corn-audit`, fresh Breaker (`self` read-only) |
| **Bootstrap, run, or maintain project-local Scripted Dogfooding for Silent Degradation, time windows, geometry + screenshots, stateful journeys, and Scale Cliffs（建立、執行或維護專案常駐實機 Dogfooding 驗證與五大盲區探針）** | `../dogfood/SKILL.md` (`/dogfood`) | `corn-explore` / `corn-search` (discovery/source wave), `self` (live drive), fresh `corn-checker` (visual review) |
| **Audit software architecture / hotspots / cycles / boundary design / CI guardrails（靜態程式碼架構健檢、熱點分析與安全重構）** | [`playbooks/arch-audit.md`](playbooks/arch-audit.md) + `../arch-audit/SKILL.md` | `corn-search` (parallel read-only), `corn-builder`, fresh `corn-checker` |
| **Introduce or evolve ast-grep AST rules, YAML Meta-Rules, paired tests, Ratchet baselines, and AGENTS.md Rule Ratchet（導入或演進 ast-grep 結構規則、YAML Meta-Rule、配對測試與 Rule Ratchet）** | `../ast-grep-guard/SKILL.md` (`/ast-grep-guard`) | `corn-search` (discovery), `corn-builder`, fresh `corn-checker` |
| **Audit LLM agent harness / KV-cache prefix / cold-prefix tokens / context-file overhead / prompt steering / benchmark grader fidelity（Agent Harness 健檢、KV 快取前綴、冷前綴與常駐規則 Token、Prompt 引導與評分器稽核）** | `../harness-audit/SKILL.md` (`/harness-audit`; hand off high-token / zero-lift context rules to `../reflect/SKILL.md` for A/B ablation) | `corn-search`, `corn-audit` (read-only), fresh `corn-checker` |
| **Explain back a complex or winding diff in plain language before merging（合併前白話重述複雜改動、暴露理解債務）** | `../explain-back/SKILL.md` (`/explain-back`) | `corn-search` / fresh `corn-checker` (read-only) |
| **Preflight a high-cost, slow, or large-scale batch task with a 2–3 item Canary Batch preview before fan-out（高耗時／高費用／大規模批次任務先跑 2–3 筆代表性小樣與預覽再放量）** | `../canary-pilot/SKILL.md` (`/canary-pilot`) | `corn-explore`, `corn-worker` / `corn-builder`, HITL gate |
| **Visualize a codebase / draw architecture, flowchart, sequence, ERD, state, or class diagram（軟體視覺化畫圖）** | `../create-diagram/SKILL.md` (`/create-diagram`) | `corn-explore` / `corn-search`, fresh `corn-checker` |
| **Map domain vocabulary & craft deep-research/requirement prompt（查證領域專有名詞地圖、聚焦方向與升級版 Prompt）** | `../lexicon/SKILL.md` (`/lexicon`) | `corn-explore` / `corn-search`, `corn-web-research` |
| **Drill from point to line to plane with living docs（由使用者持續追問、點→線→面建立整體概念並同步更新活文件）** | `../drill-with-docs/SKILL.md` (`/drill-with-docs`) | `corn-explore` / `corn-search`, `corn-web-research` |
| **Write, rewrite, or tighten docs, READMEs, RFCs, PR descriptions, or commit messages（撰寫或精簡技術文件、README 架構與去 AI 味）** | `../doc-write/SKILL.md` (`/doc-write`) | `corn-explore` (grounding), `self` |
| **Triage and deliver multiple bugs, features, or improvements under per-type contracts（批次整理並逐項執行多個 Bug、Feature 或改善）** | `../triage/SKILL.md` (`/triage`) | `corn-search`, `corn-audit`, fresh `corn-checker` |
| **Build a feature / spec-to-code（功能開發）** | [`playbooks/build.md`](playbooks/build.md) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Fix a bug / hard regression (red-first repro -> fix -> green)（先重現再修的標準修錯與回歸）** | [`playbooks/bugfix.md`](playbooks/bugfix.md) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Add an upstream Defect Guard and run a Revert Proof (current bug, already-fixed `--guard-only`, or `--from-history`)（修錯或補防線＋加自動化檢查＋暫撤修復驗證紅燈再恢復）** | `../fix-and-guard/SKILL.md` (`/fix-and-guard`) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Pause, resume, or report multi-session progress / clean up merged branches & worktrees（跨對話進度交接、續跑與分支清理）** | [`playbooks/handoff.md`](playbooks/handoff.md) | `corn-explore` (read-only), `self` |
| **General multi-step delivery or mixed engineering batch（一般多步驟開發、整合或未分類交付）** | [`playbooks/build.md`](playbooks/build.md) (or `../triage/SKILL.md` for >= 2 independent items) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Extreme speedup / memory cut / prune LOC / property tests / formal proofs（極致工程優化）** | `../forge/SKILL.md` (`/forge`) -> [`playbooks/verify.md`](playbooks/verify.md) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Distill lessons / repeated friction into rules, checks, or skills（沉澱踩坑與經驗回流）** | `../reflect/SKILL.md` (`/reflect`) | `self` (read-only proposal) |
| **Configure per-role model strength / reasoning budget（設定各角色模型強度與推理預算）** | `../setup-corn-stack/SKILL.md` (`/setup-corn-stack`) | `self` (interactive setup) |

---

## Principles Index

Load the matching leaf principle skill on demand when a review, refactor, optimization, or test audit touches that rule:

| Principle | Leaf Skill | Core Rule |
|---|---|---|
| **Verify with Evidence** | `../principle-verify-with-evidence/SKILL.md` | Every pass, fix, or benchmark requires raw command output, exit code, or diff; code reading alone is `UNVERIFIED`. |
| **Fresh Independent Review** | `../principle-fresh-independent-review/SKILL.md` | The author of code or diagram specs never approves their own work; dispatch a fresh `corn-checker` or Breaker with zero shared assumptions. |
| **Measure Before Changing** | `../principle-measure-before-changing/SKILL.md` | Capture a reproducible baseline before optimizing or refactoring, and re-measure with the exact same method afterward. |
| **Diagnose Before Refactoring** | `../principle-diagnose-before-refactoring/SKILL.md` | Trace failures to the first place state goes wrong and map boundaries before patching or restructuring; smallest clean diff. |
| **Test Behavior, Not Mocks** | `../principle-test-behavior-not-mocks/SKILL.md` | Apply the Two-Edit Bar: go **red** on behavior breaks, stay **green** on internal refactors; reject mocked-SUT and tautological tests on sight. |
| **Ground in Source Truth** | `../principle-ground-in-source-truth/SKILL.md` | Anchor every claim, symbol, diagram, and domain term in primary source code, active config, git history, or official docs rather than memory. |
| **Proportional Agent Steering** | `../principle-proportional-agent-steering/SKILL.md` | Scale agent instructions to task shape; keep project-specific paths out of core prompts, reference deferred tools only through discovery, and cut cross-surface prefix duplication. |
| **Gate Irreversible Actions** | `../principle-gate-irreversible-actions/SKILL.md` | Execute reversible local Two-Way Doors directly; pause at One-Way Doors (`git push`, any PR incl. draft PRs, protected merges, data deletion, external writes/configs) with a deterministic diff and compensation path. |
| **Lead with Structure** | `../principle-lead-with-structure/SKILL.md` | Lock top-level goals, constraints, and boundaries before decomposing complex work, and open progress or closing reports BLUF-first (conclusion -> done, remaining, next step). |

---

## Reply Contract

- Lead with the verdict or what changed for the user.
- Name each `principle-*` skill that shaped a decision and the specific choice it changed; cite only principles whose leaf `SKILL.md` you read this session.
- Back every claim with raw evidence or an explicit label (`measured`, `inferred`, or `guess`).
- State explicit Exit Criteria results and list every unverified or out-of-scope item plainly as a known limitation (`UNVERIFIED` never softens into `PASS`).
- Never hand the human a check you can run yourself.

---

## Subagent Dispatch & Model Strategy (Versionless by Design)

Models update constantly, so **never pin versioned model slugs** in prompts or agent configs. Default to **`inherit`** (follow the active session model) and step up or down with versionless capability tiers only when the task warrants it:

- **User model overrides (`/setup-corn-stack`):** Before dispatching subagents, check `~/.claude/rules/corn-stack-models.md` (Claude Code) or `~/.agents/corn-stack-models.md` (Antigravity / Codex / other harnesses) written by `/setup-corn-stack` and apply any configured per-role model and effort (`<model>` and optional `effort=<level>`):
  - If absent or malformed, fall back cleanly to **`inherit`** and the built-in versionless tiers below (do not block the run; note the issue once).
  - If `# defaults: 1` is missing, still honor valid role lines and tell the user once per session to rerun `/setup-corn-stack`.
  - Drop any unsupported `effort=` suffix on harnesses whose subagent tool has no separate effort parameter (e.g., Antigravity `invoke_subagent`).
  - **Rejected-slug fallback:** If a subagent tool rejects a model slug, never pass it again this session. Fall back to the role's default tier, then the closest valid slug in the same family, then omit `model` (`inherit`), and report the fallback.
- **Mandatory worker contract:** When dispatching `corn-builder`, `corn-worker`, `corn-checker`, or a Breaker during a `/corn-stack:corn-mode` (or `/corn-mode`) run, start the prompt with:
  `Read <abs-path-to-corn-mode-dir>/worker.md before anything else.`
  followed by the goal, scope, and exact completion criterion.
- **Coordinator-first for non-trivial work:** Keep the lead thread focused on planning, subagent dispatch, diff/evidence auditing, and concise summaries. Delegate bulk file exploration, multi-file edits, and test or verification runs to scoped subagents (`corn-search`, `corn-builder`, fresh `corn-checker`) so raw noise stays out of the lead context window.
- **Unattended / autonomous runs:** When the user explicitly asks to run end-to-end or unattended, proceed autonomously across reversible **Two-Way Door** steps (read-only inspection, local edits, local tests, local working-branch creation) and stop or return `BLOCKED` at every **One-Way Door** gate (`git push`, opening or updating any PR including draft PRs, merging to protected branches, release tags, production deploys, destructive deletion, external messages, or overwriting external configs) with a deterministic diff and compensation path unless explicitly authorized.
- **Separate shared state before parallelizing:** Give parallel subagents read-only scopes or distinct scratch files/directories; never let two parallel subagents write the same file or branch.
- **Fresh by default:** Give retries, fix rounds, and re-verification passes to a **fresh subagent** with the original brief and latest evidence. Reuse an active subagent only when it holds expensive workspace state.
- **Cross-harness dispatch & situational tiers:**

| Harness | Subagent Tool | Default | Fast / Cheap (`corn-explore`, `corn-audit`, mechanical) | Deep / Frontier (`corn-search`, `corn-builder`, `corn-checker`, Breaker) |
|---|---|---|---|---|
| **Antigravity CLI** | `invoke_subagent` | `inherit` | `flash` (or `flash_lite`) | `inherit` or `pro` |
| **Claude Code** | `Agent` | omit `model` (inherit) | `haiku` (when saving quota) | omit `model` (or `sonnet` / `opus`) |
| **Codex** | `spawn_agent` | omit `model` (inherit) | session default | session default |

- **Role map:** `corn-explore` (known-target lookup), `corn-search` (cross-file judgment), `corn-web-research` (cited web facts), `corn-audit` (checklist scan), `corn-worker` (mechanical batch, no code logic), `corn-builder` (scoped implementation), `corn-checker` (independent read-only `PASS`/`FAIL`).
