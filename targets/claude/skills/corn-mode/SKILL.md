---
name: corn-mode
description: "Single-entry intent router for corn-stack (Mode -> Playbooks -> Skills -> Principles), coordinating build, bugfix, triage, code review, verification, architecture audits, structural guards, diagramming, docs, optimization, and reflection. Use only when the user types /corn-mode or /corn-stack:corn-mode."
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
| **Verify code / test-slop audit / adversarial QA / scripted dogfooding（完整程式碼驗證、假綠稽核、黑箱壓測與實機 Dogfooding）** | `../verify/SKILL.md` (`/verify`) | `corn-checker`, `corn-audit`, fresh Breaker (`self` live drive) |
| **Review code, diff, PR, or design proposal from first principles（嚴格程式碼、Diff、PR 或設計審查）** | `../linus-review/SKILL.md` (`/linus-review`) | `corn-search` (large cross-file), fresh `corn-checker` (same-session code) |
| **Audit software architecture / hotspots / cycles / boundary design / CI guardrails（靜態程式碼架構健檢、熱點分析與安全重構）** | `../arch-audit/SKILL.md` (`/arch-audit`) | `corn-search` (parallel read-only), `corn-builder`, fresh `corn-checker` |
| **Author or evolve structural AST rules, self-checking rules, paired tests, Ratchet baselines, and Rule Ratchet（導入或演進結構規則、自我檢查規則、配對測試與 Rule Ratchet）** | `../structural-guard/SKILL.md` (`/structural-guard`) | `corn-search` (discovery), `corn-builder`, fresh `corn-checker` |
| **Visualize a codebase / draw architecture, flowchart, sequence, ERD, state, or class diagram（軟體視覺化畫圖）** | `../create-diagram/SKILL.md` (`/create-diagram`) | `corn-explore` / `corn-search`, fresh `corn-checker` |
| **Map domain vocabulary, practitioner framing & elevate engineering/learning/research prompts or rough drafts（查證專有名詞、口語轉專業表達與架構，提煉工程／學習／研究高槓桿 Prompt）** | `../lexicon/SKILL.md` (`/lexicon`) | `corn-explore` / `corn-search`, `corn-web-research` |
| **Drill from point to line to plane with living docs（由使用者持續追問、點→線→面建立整體概念並同步更新活文件）** | `../drill-with-docs/SKILL.md` (`/drill-with-docs`) | `corn-explore` / `corn-search`, `corn-web-research` |
| **Write, rewrite, or tighten docs, READMEs, RFCs, PR descriptions, or commit messages（撰寫或精簡技術文件、README 架構與去 AI 味）** | `../doc-write/SKILL.md` (`/doc-write`) | `corn-explore` (grounding), `self` |
| **Triage and deliver multiple bugs, features, or improvements under per-type contracts（批次整理並逐項執行多個 Bug、Feature 或改善）** | [`playbooks/triage.md`](playbooks/triage.md) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Build a feature / spec-to-code / batch Canary preflight（功能開發、多檔變更或 Canary Batch 預檢）** | [`playbooks/build.md`](playbooks/build.md) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Fix a bug / regression / add Defect Guard & Revert Proof（修錯、補 Defect Guard、Revert Proof 與 `--guard-only` / `--from-history`）** | [`playbooks/bugfix.md`](playbooks/bugfix.md) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Pause, resume, or report multi-session progress / clean up merged branches & worktrees（跨對話進度交接、續跑與分支清理）** | [`playbooks/handoff.md`](playbooks/handoff.md) | `corn-explore` (read-only), `self` |
| **General multi-step delivery or mixed engineering batch（一般多步驟開發、整合或未分類交付）** | [`playbooks/build.md`](playbooks/build.md) (or [`playbooks/triage.md`](playbooks/triage.md) for >= 2 independent items) | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Extreme speedup / memory cut / prune LOC / property tests / formal proofs（極致工程優化）** | `../forge/SKILL.md` (`/forge`) -> `../verify/SKILL.md` | `corn-search`, `corn-builder`, fresh `corn-checker` |
| **Distill lessons / repeated friction into rules, checks, or skills（沉澱踩坑與經驗回流）** | `../reflect/SKILL.md` (`/reflect`) | `self` (read-only proposal) |
| **Configure per-role model strength / reasoning budget（設定各角色模型強度與推理預算）** | `../setup-corn-stack/SKILL.md` (`/setup-corn-stack`) | `self` (interactive setup) |
| **Get help with corn-stack setup, picking a skill/playbook, or fixing a run（查詢 corn-stack 用法、選 skill 或排錯指南）** | `../corn-help/SKILL.md` (`/corn-help`) | `self` (read-only guide) |

---

## Principles Index

Load the matching leaf principle skill on demand when a review, refactor, optimization, or test audit touches that rule:

| Principle | Leaf Skill | Core Rule |
|---|---|---|
| **Verify with Evidence** | `../principle-verify-with-evidence/SKILL.md` | Every pass, fix, or benchmark requires raw command output, exit code, or diff; code reading alone is `UNVERIFIED`. |
| **Fresh Independent Review** | `../principle-fresh-independent-review/SKILL.md` | The author of code or diagram specs never approves their own work; dispatch a fresh `corn-checker` or Breaker with zero shared assumptions. |
| **Test Behavior, Not Mocks** | `../principle-test-behavior-not-mocks/SKILL.md` | Apply the Two-Edit Bar: go **red** on behavior breaks, stay **green** on internal refactors; reject mocked-SUT and tautological tests on sight. |
| **Diagnose Before Refactoring** | `../principle-diagnose-before-refactoring/SKILL.md` | Trace failures to the first place state goes wrong and map boundaries before patching or restructuring; smallest clean diff. |
| **Measure Before Changing** | `../principle-measure-before-changing/SKILL.md` | Capture a reproducible baseline before optimizing or refactoring, and re-measure with the exact same method afterward. |
| **Ground in Source Truth** | `../principle-ground-in-source-truth/SKILL.md` | Anchor every claim, symbol, diagram, and domain term in primary source code, active config, git history, or official docs rather than memory. |
| **Reason from First Principles** | `../principle-first-principles/SKILL.md` | Strip conventions and borrowed assumptions down to fundamental axioms, then reason up from invariants before committing to a design or third fix attempt. |
| **Gate Irreversible Actions** | `../principle-gate-irreversible-actions/SKILL.md` | Execute reversible local Two-Way Doors directly; pause at One-Way Doors (`git push`, any PR incl. draft PRs, protected merges, data deletion, external writes/configs) with a deterministic diff and compensation path. |
| **Lead with Structure** | `../principle-lead-with-structure/SKILL.md` | Lock top-level goals, constraints, and boundaries before decomposing complex work, and open progress or closing reports BLUF-first (conclusion -> done, remaining, next step). |
| **Design Around Data** | `../principle-design-around-data/SKILL.md` | Shape data structures and module ownership boundaries so special cases disappear into the normal path instead of piling on branches or flag traps. |
| **Earn Every Abstraction** | `../principle-earn-every-abstraction/SKILL.md` | Default to "no" on new abstractions, config knobs, parallel paths, and clever constructs; require real callers, simpler invariants, or measured payoff. |
| **Preserve External Contracts** | `../principle-preserve-external-contracts/SKILL.md` | Protect public APIs, CLI flags, output/file formats, defaults, and documented behavior as permanent commitments while rewriting internals freely. |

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
