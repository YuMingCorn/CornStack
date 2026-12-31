---
name: setup-corn-stack
description: "Configure per-role model and reasoning effort choices for corn-stack's 7 specialized subagents using interactive options with recommended presets."
argument-hint: "[leave blank for interactive model setup]"
disable-model-invocation: true
---

# Setup corn-stack

Configure optional per-role model and reasoning effort overrides for `corn-stack`'s 7 specialized agents (`corn-explore`, `corn-audit`, `corn-worker`, `corn-search`, `corn-web-research`, `corn-builder`, `corn-checker`). Settings stay versionless by default and live in one harness-appropriate file:

- **Claude Code:** `~/.claude/rules/corn-stack-models.md` (auto-loaded into new sessions).
- **Antigravity, Codex, and other harnesses:** `~/.agents/corn-stack-models.md` (read before dispatching subagents).

Deleting the file falls back cleanly to built-in versionless defaults (`inherit`).

## Interaction Rule

Prefer the harness's structured multiple-choice question tool (`ask_question` in Antigravity, `AskUserQuestion` in Claude Code, `question` in OpenCode), falling back to concise numbered plain-text options only when unavailable. Always list the **recommended choice first** with `(Recommended)`.

## Steps

### 1. Detect available models, tiers, and effort levels

Inspect which model tiers, concrete slugs, and effort levels are valid in the current harness's subagent tool (`invoke_subagent`, `Agent`, or `spawn_agent`):

- **Antigravity:** Versionless tiers `inherit`, `flash_lite`, `flash`, `pro`, plus any concrete model slugs confirmed available in the active harness (including effort-qualified slugs such as `<Model> (Low|Medium|High|XHigh)`).
- **Claude Code:** Versionless aliases `inherit` (omit `model`), `haiku`, `sonnet`, `opus`, plus confirmed available slugs and effort levels.
- **Codex / other harnesses without per-subagent switching:** Session default (`inherit`), unless explicit model profiles or effort levels are confirmed available.

Group confirmed slugs by model family and effort variants (`low`, `medium`, `high`, `xhigh`, or `default`). Never invent or write an unconfirmed slug or unsupported effort level (`inherit` is always valid).

### 2. Read existing config

Check the harness settings file (`~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md`). If present, read `# defaults:`, `# budget:`, and role entries (`role: <model> [effort=<level>]`). If `# defaults: 1` is missing, note once that it predates schema v1 and rewrite in Step 5 format while keeping valid choices. Drop unknown/retired role names and report what was dropped. If absent, start from `inherit` / `default`.

### 3. Ask for a starting preset

Ask with the structured question tool (noting any existing `# budget:`):
- `medium — balanced models & effort (Recommended)`
- `small — fast / economical models & lower effort`
- `large — maximum reasoning models & high/xhigh effort`
- `Custom — pick model & effort per group or role` (starts from existing config or `medium`)

### 4. Map preset and optionally customize

Map the preset across the 3 role groups, falling back to `inherit` (or closest confirmed tier) if unavailable (in Codex, map all 3 groups to `inherit` with only supported effort levels):

| Group | Agents | `small` (Model / Effort) | `medium` (Recommended) | `large` (Model / Effort) |
|---|---|---|---|---|
| **Lightweight** | `corn-explore`, `corn-audit`, `corn-worker` | Antigravity: `flash_lite` / Claude: `haiku` · `low` | Antigravity: `flash` / Claude: `haiku` · `low` | Antigravity: `flash` / Claude: `sonnet` · `medium` |
| **Mainline** | `corn-search`, `corn-web-research`, `corn-builder` | Antigravity: `flash` / Claude: `sonnet` · `medium` | `inherit` (both) · `default` (`medium` for concrete) | Antigravity: `pro` / Claude: `opus` · `high` |
| **Review** | `corn-checker` | `inherit` (or `flash` / `sonnet`) · `medium` | Antigravity: `inherit` / Claude: `opus` · `high` | Antigravity: `pro` / Claude: `opus` · `xhigh` (fallback `high`) |

Display the 7-row role table (`Agent | Group | Model | Effort`). Unless `Custom` was picked in Step 3, ask:
- `Accept recommended mapping as-is (Recommended)`
- `Customize by group (Lightweight / Mainline / Review)`
- `Customize individual roles (pick specific roles)`

If customizing, read [`references/customization-and-schema.md`](references/customization-and-schema.md) to run the group/role pickers and `(model, effort)` validation before Step 5.

### 5. Write the settings file idempotently

Read the schema template in [`references/customization-and-schema.md`](references/customization-and-schema.md) and overwrite the target file cleanly with `# defaults: 1`, `# budget: <preset>`, and all 7 validated role lines.

### 6. Confirm the written file path

Report the exact absolute path written, the final 7-row `Model` and `Effort` table, and any dropped/adjusted entries. Note that Claude Code applies `~/.claude/rules/` on new sessions, Antigravity/Codex read `~/.agents/corn-stack-models.md` on dispatch, rerunning updates idempotently, and deleting restores versionless `inherit` defaults.
