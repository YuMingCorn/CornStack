---
name: corn-mode
description: "Entrypoint router for corn-stack unifying verification playbooks (/test-slop-audit + /adversarial-qa + checker), architecture health audits (/arch-audit), visual architecture diagrams (/arch-diagram), domain lexicon translation (/lexicon), first-principles analysis (/first-principle), and measured optimization (/forge). Use only when the user types /corn-mode or /corn-stack:corn-mode."
argument-hint: "[describe your task, or: setup | verify | slop-audit | arch-audit | diagram | lexicon | principle | forge | build | bugfix]"
disable-model-invocation: true
---

# Corn Mode

Single entrypoint and intent router for `corn-stack` (`/corn-stack:corn-mode` in plugin installs, `/corn-mode` standalone, or `$corn-mode` in Codex). Read the user's request, match the first fitting row below, load only that playbook or skill, copy multi-step playbook steps into the checklist tool (`update_steps` in Antigravity) before executing, and enforce the rules below across every subagent.

Optional argument: `[describe the task in natural language, or: verify | slop-audit | arch-audit | diagram | lexicon | principle | forge | build | bugfix | setup]`.

---

## Intent & Playbook Router

Check top to bottom and load only what fires. When a task chains multiple intents (for example: analyze principles -> build -> verify), run them in order with an explicit handoff between stages.

| User Intent / Task Shape | Route To | Primary Roles |
|---|---|---|
| **Analyze principles / break down fundamentals / question assumptions（分析原理、拆解本質）** | `../first-principle/SKILL.md` (`/first-principle`) | `search`, `web-research` (read-only) |
| **Audit test suite for AI mock-slop only（只掃假綠測試／mock 灌水）** | `../test-slop-audit/SKILL.md` (`/test-slop-audit`) | `audit` / `checker` (read-only) |
| **Verify code / release gate / black-box adversarial QA（完整程式碼驗證與黑箱壓測）** | [`playbooks/verify.md`](playbooks/verify.md) + `../test-slop-audit/SKILL.md` + `../adversarial-qa/SKILL.md` | `checker`, `audit`, fresh Breaker (`self` read-only) |
| **Audit software architecture / hotspots / cycles / boundary design / CI guardrails（架構健檢、熱點分析與安全重構）** | [`playbooks/arch-audit.md`](playbooks/arch-audit.md) + `../arch-audit/SKILL.md` | `search` (parallel read-only), `builder`, fresh `checker` |
| **Visualize a codebase / draw architecture, flowchart, or sequence diagram（軟體視覺化畫圖）** | `../arch-diagram/SKILL.md` (`/arch-diagram`) | `explore` / `search`, fresh `checker` |
| **Translate domain vocabulary for humans（領域專業詞彙：名詞、動詞、形容詞）** | `../lexicon/SKILL.md` (`/lexicon`) | `explore` / `search`, `web-research` |
| **Build a feature / spec-to-code（功能開發）** | [`playbooks/build.md`](playbooks/build.md) | `search`, `builder`, fresh `checker` |
| **Fix a bug / hard regression（修錯與回歸）** | [`playbooks/bugfix.md`](playbooks/bugfix.md) | `search`, `builder`, fresh `checker` |
| **Extreme speedup / memory cut / prune LOC / property tests / formal proofs（極致工程優化）** | `../forge/SKILL.md` (`/forge`) -> [`playbooks/verify.md`](playbooks/verify.md) | `search`, `builder`, fresh `checker` |
| **Configure per-role model strength / reasoning budget（設定各角色模型強度與推理預算）** | `../setup-corn-stack/SKILL.md` (`/setup-corn-stack`) | `self` (interactive setup) |

---

## Principles Index

Load the matching leaf principle skill on demand when a review, refactor, optimization, or test audit touches that rule:

| Principle | Leaf Skill | Core Rule |
|---|---|---|
| **Verify with evidence** | `../principle-verify-with-evidence/SKILL.md` | Every pass, fix, or benchmark requires raw command output, exit code, or diff; code reading alone is `UNVERIFIED`. |
| **Fresh independent review** | `../principle-fresh-independent-review/SKILL.md` | The author of code or diagram specs never approves their own work; dispatch a fresh `checker` or Breaker with zero shared assumptions. |
| **Measure before changing** | `../principle-measure-before-changing/SKILL.md` | Capture a reproducible baseline before optimizing or refactoring, and re-measure with the exact same method afterward. |
| **Diagnose before refactoring** | `../principle-diagnose-before-refactoring/SKILL.md` | Trace failures to the first place state goes wrong and map boundaries before patching or restructuring; smallest clean diff. |
| **Test behavior, not mocks** | `../principle-test-behavior-not-mocks/SKILL.md` | Apply the Two-Edit Bar: go **red** on behavior breaks, stay **green** on internal refactors; reject mocked-SUT and tautological tests on sight. |
| **Ground in source truth** | `../principle-ground-in-source-truth/SKILL.md` | Ground every claim in verified files or tool output; offload broad searches/audits to subagents and pause before irreversible or external writes (`git push`, PRs, data deletion, force-overwriting home configs). |

---

## Reply Contract

- Lead with the verdict or what changed for the user.
- Back every claim with raw evidence or an explicit label (`measured`, `inferred`, or `guess`).
- Never hand the human a check you can run yourself.

---

## Subagent Dispatch & Model Strategy (Versionless by Design)

Models update constantly, so **never pin versioned model slugs** in prompts or agent configs. Default to **`inherit`** (follow the active session model) and step up or down with versionless capability tiers only when the task warrants it:

- **User model overrides (`/setup-corn-stack`):** Before dispatching subagents, check `~/.claude/rules/corn-stack-models.md` (Claude Code) or `~/.agents/corn-stack-models.md` (Antigravity / Codex / other harnesses) written by `/setup-corn-stack` and apply any configured per-role model strength or reasoning budget; if absent, fall back to **`inherit`** and the built-in versionless tiers below.
- **Mandatory worker contract:** When dispatching `builder`, `worker`, `checker`, or a Breaker during a `/corn-stack:corn-mode` (or `/corn-mode`) run, start the prompt with:
  `Read <abs-path-to-corn-mode-dir>/worker.md before anything else.`
  followed by the goal, scope, and exact completion criterion.
- **Fresh by default:** Give retries, fix rounds, and re-verification passes to a **fresh subagent** with the original brief and latest evidence. Reuse an active subagent only when it holds expensive workspace state.
- **Cross-harness dispatch & situational tiers:**

| Harness | Subagent Tool | Default | Fast / Cheap (`explore`, `audit`, mechanical) | Deep / Frontier (`search`, `builder`, `checker`, Breaker) |
|---|---|---|---|---|
| **Antigravity CLI** | `invoke_subagent` | `inherit` | `flash` (or `flash_lite`) | `inherit` or `pro` |
| **Claude Code** | `Agent` | omit `model` (inherit) | `haiku` (when saving quota) | omit `model` (or `sonnet` / `opus`) |
| **Codex** | `spawn_agent` | omit `model` (inherit) | session default | session default |

- **Role map:** `explore` (known-target lookup), `search` (cross-file judgment), `web-research` (cited web facts), `audit` (checklist scan), `worker` (mechanical batch, no code logic), `builder` (scoped implementation), `checker` (independent read-only `PASS`/`FAIL`).
