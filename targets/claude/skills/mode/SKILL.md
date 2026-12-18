---
name: mode
description: "Entrypoint router for corn-stack unifying code verification (/adversarial-qa + checker), domain lexicon translation (/lexicon), first-principles analysis (/first-principle), prompt rewriting (/sharpen + /reframe), optimization (/forge), and session review (/session-review). Use only when the user types /mode or /corn-stack:mode."
argument-hint: "[verify | lexicon | principle | sharpen | reframe | forge | review | build | bugfix | task]"
disable-model-invocation: true
---

# Corn Stack Mode

Single entrypoint and intent router for `corn-stack` (`/corn-stack:mode` in plugin installs, `/mode` standalone, or `$mode` in Codex). Read the user's request, match the first fitting row in the router below, load only that playbook or skill, and enforce the non-negotiable standards across every subagent.

Optional argument: `[verify | lexicon | principle | sharpen | reframe | forge | review | build | bugfix | or describe the task directly]`.

---

## Intent & Playbook Router

Check top to bottom and load only what fires. When a task chains multiple intents (for example: analyze principles -> rewrite prompt -> build -> verify), run them in order with an explicit handoff between stages.

| User Intent / Task Shape | Route To | Primary Roles |
|---|---|---|
| **Analyze principles / break down fundamentals / question assumptions（需要分析原理、拆解本質）** | `../first-principle/SKILL.md` (`/first-principle`) | `search`, `web-research` (read-only) |
| **Rewrite a prompt / raise method & acceptance bar（需要重寫 prompt）** | `../sharpen/SKILL.md` (`/sharpen`) — if the request is still ambiguous, run `../reframe/SKILL.md` first | `search`, `web-research` |
| **Clarify an ambiguous problem & key terms before acting（釐清問題、不實作）** | `../reframe/SKILL.md` (`/reframe`) | `explore`, `web-research` (read-only) |
| **Verify code / audit test slop / black-box adversarial QA（程式碼驗證）** | [`playbooks/verify.md`](playbooks/verify.md) + `../adversarial-qa/SKILL.md` | `checker`, `audit`, fresh Breaker (`self` read-only) |
| **Translate domain vocabulary for humans（領域專業詞彙：名詞、動詞、形容詞）** | [`playbooks/lexicon.md`](playbooks/lexicon.md) + `../lexicon/SKILL.md` | `explore` / `search`, `web-research` |
| **Build a feature / spec-to-code（功能開發）** | [`playbooks/build.md`](playbooks/build.md) | `search`, `builder`, fresh `checker` |
| **Fix a bug / hard regression（修錯與回歸）** | [`playbooks/bugfix.md`](playbooks/bugfix.md) | `search`, `builder`, fresh `checker` |
| **Extreme speedup / memory cut / prune LOC / property tests / formal proofs** | `../forge/SKILL.md` (`/forge`) -> [`playbooks/verify.md`](playbooks/verify.md) | `search`, `builder`, fresh `checker` |
| **Review past sessions to learn habits & propose rules/skills** | `../session-review/SKILL.md` (`/session-review`) | `search` |
| **Audit agent docs / restate goal before starting** | `../context-audit/SKILL.md`, `../restate/SKILL.md` | `audit`, read-only |

---

## Non-Negotiable Principles

1. **Evidence over prose.** Every claim of pass, fix, or benchmark requires raw command output, exit code, or diff. Code reading alone is `UNVERIFIED` (which counts as `FAIL`).
2. **Breaker / Builder isolation.** The agent that writes production code never approves its own work. Dispatch a fresh `checker` or `adversarial-qa` Breaker with zero shared implementation assumptions.
3. **Two-edit test bar.** Every test must go **red** when observable behavior breaks and stay **green** when internals are refactored without changing behavior. Reject mocked-SUT and tautological tests on sight.
4. **Root cause, smallest diff.** Trace failures to the first place state goes wrong and fix there; skip speculative abstractions.
5. **Guard the context window.** Offload broad codebase searches, multi-file audits, web lookups, and hostile verification to subagents (`explore`, `search`, `web-research`, `audit`, `checker`); keep the main thread crisp.
6. **Autonomy boundary.** Proceed directly on reversible local reads, probes, and scoped edits; pause for explicit approval before irreversible or external writes (`git push`, opening PRs, deleting user data, force-overwriting home configs).

---

## Subagent Dispatch & Model Strategy (Versionless by Design)

Models update constantly, so **never pin versioned model slugs** in prompts or agent configs. Default to **`inherit`** (follow the active session model) and step up or down with versionless capability tiers only when the task warrants it:

- **Mandatory worker contract:** When dispatching `builder`, `worker`, `checker`, or a Breaker during a `/corn-stack:mode` (or `/mode`) run, start the prompt with:
  `Read <abs-path-to-mode-dir>/worker.md before anything else.`
  followed by the goal, scope, and exact completion criterion.
- **Fresh by default:** Give retries, fix rounds, and re-verification passes to a **fresh subagent** with the original brief and latest evidence. Reuse an active subagent only when it holds expensive workspace state.
- **Cross-harness dispatch & situational tiers:**

| Harness | Subagent Tool | Default | Fast / Cheap (`explore`, `audit`, mechanical) | Deep / Frontier (`search`, `builder`, `checker`, Breaker) |
|---|---|---|---|---|
| **Antigravity CLI** | `invoke_subagent` | `inherit` | `flash` (or `flash_lite`) | `inherit` or `pro` |
| **Claude Code** | `Agent` | omit `model` (inherit) | `haiku` (when saving quota) | omit `model` (or `sonnet` / `opus`) |
| **Codex** | `spawn_agent` | omit `model` (inherit) | session default | session default |

- **Role map:** `explore` (known-target lookup), `search` (cross-file judgment), `web-research` (cited web facts), `audit` (checklist scan), `worker` (mechanical batch, no code logic), `builder` (scoped implementation), `checker` (independent read-only `PASS`/`FAIL`).
