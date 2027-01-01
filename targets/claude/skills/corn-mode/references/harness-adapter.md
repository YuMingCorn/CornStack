# Harness Adapter & Subagent Dispatch Reference

Read this file before dispatching subagents, resolving `/setup-corn-stack` model overrides, or running parallel isolated worktrees under `corn-mode`.

## 1. Direct-File Composition (Never Call `Skill` Tool)

All `corn-stack` skills set `disable-model-invocation: true` (and `allow_implicit_invocation: false` in Codex). Under this setting, harness `Skill` tools (such as Claude Code's `Skill` tool) reject programmatic sibling calls.

- **Always read directly:** Load routed `playbooks/*.md`, `../<skill>/SKILL.md`, `references/*.md`, and `../principle-*/SKILL.md` with the file reader tool.
- **Resolve the install root once:** If the active prompt does not expose the absolute path of `skills/corn-mode/`, locate `corn-mode/SKILL.md` once under the active plugin/skills root (`~/.gemini/config/plugins/corn-stack/`, `~/.claude/plugins/`, `~/.agents/skills/`, or the local repo checkout) so relative paths and `worker.md` resolve cleanly.

## 2. Harness Dispatch, Agent Naming & Isolation Primitives

| Harness | Subagent Tool | Agent Name (Plugin vs Manual) | Non-Forked Fresh Context | Parallel Write Isolation | Default / Fast / Deep Tiers |
|---|---|---|---|---|---|
| **Antigravity CLI** | `invoke_subagent` | `<agent>` (`corn-checker`) | Default (fresh conversation) | `Workspace: share` or `branch` | `inherit` / `flash` (`flash_lite`) / `inherit` or `pro` |
| **Claude Code** | `Agent` | Plugin: `corn-stack:<agent>`; Manual: `<agent>` | Default (fresh context) | `isolation: "worktree"` | omit `model` / `haiku` / omit `model` (`sonnet` / `opus`) |
| **Codex** | `spawn_agent` | `<agent>` (`corn-checker`) | Explicitly disable/avoid parent context fork; pass only the self-contained brief | Separate `git worktree` per writer | omit `model` / session default / session default |

**Non-Forked Fresh Context Rule:** Every fresh `corn-checker`, Breaker, and per-item `corn-builder` must start with an empty, non-forked conversation context. Inheriting parent chat history contaminates `Fresh Independent Review` and leaks author assumptions.

**Role map:** `corn-explore` (known-target lookup), `corn-search` (cross-file judgment), `corn-web-research` (cited web facts), `corn-audit` (checklist scan), `corn-worker` (mechanical batch, no code logic), `corn-builder` (scoped implementation), `corn-checker` (independent read-only `PASS`/`FAIL`).

## 3. User Model Overrides (`/setup-corn-stack`) & Fallback

Before dispatching subagents, check `~/.claude/rules/corn-stack-models.md` (Claude Code) or `~/.agents/corn-stack-models.md` (Antigravity / Codex / other harnesses):

- Apply configured per-role `<model>` and optional `effort=<level>` overrides verbatim whenever the harness subagent tool accepts that model value (do not downgrade configured named models to generic tiers).
- If the file is absent or malformed, fall back cleanly to **`inherit`** and the versionless tiers above (note once; do not block the run).
- If `# defaults: 1` is missing, honor valid role lines and advise once per session to rerun `/setup-corn-stack`.
- Drop any unsupported `effort=` suffix on harnesses whose subagent tool has no separate effort parameter (e.g., Antigravity `invoke_subagent`).
- **Rejected-slug fallback:** If a subagent tool rejects a model slug, never pass it again in this session. Fall back to the role's default tier, then the closest valid slug in the same family, then omit `model` (`inherit`), and report the fallback.
