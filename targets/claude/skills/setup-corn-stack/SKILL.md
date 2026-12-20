---
name: setup-corn-stack
description: "Configure per-role model and reasoning effort choices for corn-stack's 7 specialized subagents using interactive options with recommended presets. Use only when the user types /setup-corn-stack."
argument-hint: "[leave blank for interactive model setup]"
disable-model-invocation: true
---

# Setup corn-stack

Configure optional per-role model and reasoning effort overrides for `corn-stack`'s 7 specialized agents (`corn-explore`, `corn-audit`, `corn-worker`, `corn-search`, `corn-web-research`, `corn-builder`, `corn-checker`). Settings are versionless by default and live in one harness-appropriate file:

- **Claude Code:** `~/.claude/rules/corn-stack-models.md` (automatically loaded by Claude Code into new sessions).
- **Antigravity, Codex, and other harnesses:** `~/.agents/corn-stack-models.md` (read when dispatching subagents).

Deleting the settings file falls back cleanly to built-in versionless defaults (`inherit`).

## Interaction Rule

Always prefer the harness's structured multiple-choice question tool (`ask_question` in Antigravity, `AskUserQuestion` in Claude Code, `question` in OpenCode) when asking the user to pick a preset, model, or effort level. Fall back to concise numbered options in plain text only when the harness has no question tool.

Always place the **recommended choice first** and label it with `(Recommended)` so the user can accept sensible defaults in one click or override model and effort explicitly.

## Steps

### 1. Detect available models, tiers, and effort levels

Inspect which model tiers, concrete slugs, and effort levels are valid in the current harness's subagent tool (`invoke_subagent` in Antigravity, `Agent` in Claude Code, `spawn_agent` in Codex):

- **Antigravity:** Versionless tiers `inherit`, `flash_lite`, `flash`, `pro`, plus any concrete model slugs confirmed available in the active harness (including effort-qualified slugs such as `<Model> (Low)`, `<Model> (Medium)`, `<Model> (High)`, `<Model> (XHigh)`).
- **Claude Code:** Versionless aliases `inherit`, `haiku`, `sonnet`, `opus` (where `inherit` omits the `model` parameter to match the parent session), plus any confirmed available slugs and effort levels.
- **Codex (and other harnesses without per-subagent switching):** Session default (`inherit` / omit `model`), unless explicit model profiles or reasoning effort levels are confirmed available by the harness.

Group any confirmed concrete slugs by **model family** and **available effort levels** (`low`, `medium`, `high`, `xhigh`, or `default` when a tier/slug has no effort variants). Never invent or write an unconfirmed model slug or unsupported effort level. `inherit` is always valid in every harness.

### 2. Read existing config

Check whether the settings file for the current harness already exists:

- Claude Code: `~/.claude/rules/corn-stack-models.md`
- Antigravity / Codex / other harnesses: `~/.agents/corn-stack-models.md`

If present, read its `# defaults:` line, `# budget:` line, and existing role entries (`role: <model>` or `role: <model> effort=<level>`) as the current state. If `# defaults: 1` is missing, note once that the file predates schema v1 and rewrite it in the Step 5 format while keeping valid user choices. Treat entries without `effort=` as `default` (or read the effort embedded in the concrete slug). Drop any retired or unknown role names (anything outside the 7 roles above) and report what was dropped. If absent, start from the built-in versionless defaults (`inherit`, `default` effort).

### 3. Ask for a starting preset (with recommended default)

Use the structured question tool to ask for a starting preset. Mention the current `# budget:` if an existing settings file defines one, and offer these options in order:

- `medium — balanced models & effort (Recommended)`
- `small — fast / economical models & lower effort`
- `large — maximum reasoning models & high/xhigh effort`
- `Custom — pick model & effort per group or role` (starts from current config if present, or `medium` defaults otherwise)

### 4. Map preset and let the user choose Model and Effort via options

Map the chosen preset to the 3 groups of `corn-stack`'s 7 agents, falling back to `inherit` (or the closest confirmed tier) if a tier is unavailable in the current harness:

| Group | Agents | `small` (Model / Effort) | `medium` (Recommended default) | `large` (Model / Effort) |
|---|---|---|---|---|
| **Lightweight** | `corn-explore`, `corn-audit`, `corn-worker` | Antigravity: `flash_lite` / Claude: `haiku` · `low` | Antigravity: `flash` / Claude: `haiku` · `low` | Antigravity: `flash` / Claude: `sonnet` · `medium` |
| **Mainline** | `corn-search`, `corn-web-research`, `corn-builder` | Antigravity: `flash` / Claude: `sonnet` · `medium` | `inherit` (both) · `default` (`medium` for concrete models) | Antigravity: `pro` / Claude: `opus` · `high` |
| **Review** | `corn-checker` | `inherit` (or `flash` / `sonnet`) · `medium` | Antigravity: `inherit` / Claude: `opus` · `high` | Antigravity: `pro` / Claude: `opus` · `xhigh` (fallback `high`) |

In **Codex** (or when only session default is available), map all 3 groups to `inherit` and keep only harness-supported effort levels (or `default`).

Display the resulting 7-row role table (`Agent | Group | Model | Effort`) and, unless the user already selected `Custom` in Step 3, ask with the structured question tool how to proceed:

- `Accept recommended mapping as-is (Recommended)`
- `Customize by group (Lightweight / Mainline / Review)`
- `Customize individual roles (pick specific roles)`

If the user chooses to customize (or chose `Custom` in Step 3):

1. **Select scope:**
   - For **by group**, use a multi-select structured question with `Lightweight (corn-explore, corn-audit, corn-worker)`, `Mainline (corn-search, corn-web-research, corn-builder)`, and `Review (corn-checker)` (pre-suggesting all 3 or letting the user pick which groups to edit).
   - For **individual roles**, use a multi-select structured question listing all 7 roles (`corn-explore`, `corn-audit`, `corn-worker`, `corn-search`, `corn-web-research`, `corn-builder`, `corn-checker`).
2. **Choose Model & Effort with options for each selected group or role:**
   Bundle two questions in the structured question tool for each selected group or role:
   - **Model:** Place the preset's recommended model first with `(Recommended)`, followed by `inherit` (if not already first), other confirmed versionless tiers (`flash_lite`, `flash`, `pro` or `haiku`, `sonnet`, `opus`), and confirmed concrete model families detected in Step 1.
   - **Effort:** Place the preset's recommended effort first with `(Recommended)`, followed by the valid effort options (`default` — use model/session default, `low`, `medium`, `high`, `xhigh`) supported by the active harness.
3. **Resolve `(model, effort)` and validate:**
   - If the chosen model is a concrete family whose confirmed slugs embed effort (e.g., `<Model> (Low|Medium|High|XHigh)` or `...-<effort>`), resolve `(model, effort)` to the exact confirmed slug. If that exact effort does not exist for that family, fall back to the highest confirmed effort at or below the target (or ask the user to choose among that family's confirmed effort options).
   - If the active harness supports a separate effort parameter (e.g., Claude Code `Agent` `effort`), keep the tier/alias and attach `effort=<level>` whenever effort is not `default`. If the harness has no separate effort parameter (e.g., Antigravity `invoke_subagent` with versionless tiers `flash_lite`, `flash`, `pro`, `inherit`), omit `effort=` and record only the confirmed model/tier (use an effort-qualified concrete slug only when the user explicitly selects one confirmed in Step 1).
   - Re-display the updated 7-row role table (`Agent | Group | Model | Effort`) and verify that every non-`inherit` model and effort was confirmed in Step 1 before writing.

### 5. Write the settings file idempotently

Create the parent directory if needed and overwrite the entire settings file so repeated runs stay idempotent. Use this exact structure (no frontmatter required):

```markdown
# corn-stack model configuration. One line per role.
# Format: <role>: <model> [effort=<level>] (omit effort= when default, unsupported by harness, or embedded in a concrete slug)
# Delete this file (or any role line) to fall back to built-in versionless defaults (inherit).
# defaults: 1
# budget: medium
corn-explore: flash
corn-audit: flash
corn-worker: flash
corn-search: inherit
corn-web-research: inherit
corn-builder: inherit
corn-checker: inherit
```

Replace `# budget: medium` with the chosen preset (`small`, `medium`, `large`, or `custom`) and write each role line with the validated model and effort choice. On harnesses with a separate effort parameter (e.g., Claude Code), include `effort=<level>` when non-default (for example `corn-explore: haiku effort=low`, `corn-checker: opus effort=high`). When a concrete slug already embeds its effort level (for example `<Model> (High)`) or the harness has no separate effort parameter, write the exact confirmed slug/tier without a redundant or unsupported `effort=` suffix.

### 6. Confirm the written file path

Tell the user the exact absolute path written (`~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md`), summarize the final per-role `Model` and `Effort` table plus any overrides or dropped lines, and note:

- In **Claude Code**, changes apply to new sessions automatically via `~/.claude/rules/`.
- In **Antigravity, Codex, and other harnesses**, subagent dispatch reads `~/.agents/corn-stack-models.md`.
- Re-running `/setup-corn-stack` updates the configuration; deleting the file restores built-in versionless defaults.
