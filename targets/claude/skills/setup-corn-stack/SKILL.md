---
name: setup-corn-stack
description: "Configure per-role model choices and reasoning budget for corn-stack's 7 specialized subagents using versionless tiers or confirmed harness models. Use only when the user types /setup-corn-stack."
argument-hint: "[leave blank for interactive model setup]"
disable-model-invocation: true
---

# Setup corn-stack

Configure optional per-role model overrides for `corn-stack`'s 7 specialized agents (`explore`, `audit`, `worker`, `search`, `web-research`, `builder`, `checker`). Settings are versionless by design and live in one harness-appropriate file:

- **Claude Code:** `~/.claude/rules/corn-stack-models.md` (automatically loaded by Claude Code into new sessions).
- **Antigravity, Codex, and other harnesses:** `~/.agents/corn-stack-models.md` (read when dispatching subagents).

Deleting the settings file falls back cleanly to built-in versionless defaults (`inherit`).

## Steps

### 1. Detect available models and tiers

Inspect which model tiers or concrete slugs are valid in the current harness's subagent tool (`invoke_subagent` in Antigravity, `Agent` in Claude Code, `spawn_agent` in Codex):

- **Antigravity:** Versionless tiers `inherit`, `flash_lite`, `flash`, `pro`, plus any concrete model slugs confirmed available in the active harness.
- **Claude Code:** Versionless aliases `haiku`, `sonnet`, `opus`, `inherit` (where `inherit` omits the `model` parameter to match the parent session), plus any confirmed available slugs.
- **Codex (and other harnesses without per-subagent switching):** Session default (`inherit` / omit `model`), unless explicit model profiles are confirmed available by the harness.

Never invent or write an unconfirmed model slug. `inherit` is always valid in every harness.

### 2. Read existing config

Check whether the settings file for the current harness already exists:

- Claude Code: `~/.claude/rules/corn-stack-models.md`
- Antigravity / Codex / other harnesses: `~/.agents/corn-stack-models.md`

If present, read its `# budget:` line and existing `role: model` entries as the current state. Drop any retired or unknown role names (anything outside the 7 roles above) and report what was dropped. If absent, start from the built-in versionless defaults (`inherit`).

### 3. Ask for a budget preset

Prefer the harness's structured question tool if available (for example `AskUserQuestion` in Claude Code); otherwise ask concisely in plain text. Mention the current budget if an existing settings file defines one, and offer these three presets:

- `small` — fast / economical
- `medium` — balanced (recommended default)
- `large` — maximum reasoning strength

### 4. Map preset to the 3 agent groups and allow overrides

Map the chosen budget preset to the 3 groups of `corn-stack`'s 7 agents, falling back to `inherit` (or the closest confirmed tier) if a tier is unavailable in the current harness:

| Group | Agents | `small` | `medium` (default) | `large` |
|---|---|---|---|---|
| **Lightweight** | `explore`, `audit`, `worker` | Antigravity: `flash_lite` / Claude: `haiku` | Antigravity: `flash` / Claude: `haiku` | Antigravity: `flash` / Claude: `sonnet` |
| **Mainline** | `search`, `web-research`, `builder` | Antigravity: `flash` / Claude: `sonnet` | `inherit` (both) | Antigravity: `pro` / Claude: `opus` |
| **Review** | `checker` | `inherit` (or `flash` / `sonnet`) | Antigravity: `inherit` / Claude: `opus` | Antigravity: `pro` / Claude: `opus` |

In **Codex** (or when only session default is available), map all 3 groups to `inherit`.

Display the resulting 7-row role table (`Agent | Group | Model`) and ask whether to accept it as-is or override any individual role (including setting any role to `inherit` or another confirmed tier/slug). Validate that every non-`inherit` value was confirmed in Step 1 before proceeding.

### 5. Write the settings file idempotently

Create the parent directory if needed and overwrite the entire settings file so repeated runs stay idempotent. Use this exact structure (no frontmatter required):

```markdown
# corn-stack model configuration. One line per role.
# Delete this file (or any role line) to fall back to built-in versionless defaults (inherit).
# budget: medium
explore: flash
audit: flash
worker: flash
search: inherit
web-research: inherit
builder: inherit
checker: inherit
```

Replace `# budget: medium` with the chosen preset (`small`, `medium`, or `large`) and each line with the validated choice for that role.

### 6. Confirm the written file path

Tell the user the exact absolute path written (`~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md`), summarize any overrides or dropped lines, and note:

- In **Claude Code**, changes apply to new sessions automatically via `~/.claude/rules/`.
- In **Antigravity, Codex, and other harnesses**, subagent dispatch reads `~/.agents/corn-stack-models.md`.
- Re-running `/setup-corn-stack` updates the configuration; deleting the file restores built-in versionless defaults.
