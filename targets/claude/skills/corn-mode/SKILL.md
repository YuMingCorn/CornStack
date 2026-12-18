---
name: corn-mode
description: "Entrypoint router for corn-stack unifying verification playbooks (/test-slop-audit + /adversarial-qa + checker), architecture health audits (/arch-audit), visual architecture diagrams (/arch-diagram), domain lexicon translation (/lexicon), first-principles analysis (/first-principle), and measured optimization (/forge). Use only when the user types /corn-mode or /corn-stack:corn-mode."
argument-hint: "[describe your task, or: verify | slop-audit | arch-audit | diagram | lexicon | principle | forge | build | bugfix]"
disable-model-invocation: true
---

# Corn Mode

Single entrypoint and intent router for `corn-stack` (`/corn-stack:corn-mode` in plugin installs, `/corn-mode` standalone, or `$corn-mode` in Codex). Read the user's request, match the first fitting row below, load only that playbook or skill, copy multi-step playbook steps into the checklist tool (`update_steps` in Antigravity) before executing, and enforce the rules below across every subagent.

Optional argument: `[describe the task in natural language, or: verify | slop-audit | arch-audit | diagram | lexicon | principle | forge | build | bugfix]`.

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

---

## Non-Negotiable Principles

1. **Evidence over prose.** Every claim of pass, fix, or benchmark requires raw command output, exit code, or diff. Code reading alone is `UNVERIFIED` (which counts as `FAIL`).
2. **Breaker / Builder isolation.** The agent that writes production code or authors a diagram spec never approves its own work. Dispatch a fresh `checker` or `adversarial-qa` Breaker with zero shared implementation assumptions.
3. **Two-edit test bar.** Every test must go **red** when observable behavior breaks and stay **green** when internals are refactored without changing behavior. Reject mocked-SUT and tautological tests on sight.
4. **Root cause, smallest diff.** Trace failures to the first place state goes wrong and fix there; skip speculative abstractions.
5. **Guard the context window.** Offload broad codebase searches, multi-file audits, web lookups, and hostile verification to subagents (`explore`, `search`, `web-research`, `audit`, `checker`); keep the main thread crisp.
6. **Autonomy boundary.** Proceed directly on reversible local reads, probes, and scoped edits; pause for explicit approval before irreversible or external writes (`git push`, opening PRs, deleting user data, force-overwriting home configs).

---

## Reply Contract

- Lead with the verdict or what changed for the user.
- Back every claim with raw evidence or an explicit label (`measured`, `inferred`, or `guess`).
- Never hand the human a check you can run yourself.

---

## Subagent Dispatch & Model Strategy (Versionless by Design)

Models update constantly, so **never pin versioned model slugs** in prompts or agent configs. Default to **`inherit`** (follow the active session model) and step up or down with versionless capability tiers only when the task warrants it:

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
