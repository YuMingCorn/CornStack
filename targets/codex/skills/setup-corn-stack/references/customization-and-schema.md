# Customization Flow & Config File Schema

Load this reference from `/setup-corn-stack` when the user customizes model/effort choices by group or individual role, or before writing the Step 5 config file.

## Customizing by Group or Individual Role

1. **Select scope:**
   - **By group:** Multi-select structured question with `Lightweight (corn-explore, corn-audit, corn-worker)`, `Mainline (corn-search, corn-web-research, corn-builder)`, and `Review (corn-checker)`.
   - **Individual roles:** Multi-select listing all 7 roles (`corn-explore`, `corn-audit`, `corn-worker`, `corn-search`, `corn-web-research`, `corn-builder`, `corn-checker`).
2. **Choose Model & Effort per selected group or role** (bundle two structured questions):
   - **Model:** Place the preset's recommended model first with `(Recommended)`, followed by `inherit` (if not first), other confirmed versionless tiers (`flash_lite`, `flash`, `pro` or `haiku`, `sonnet`, `opus`), and confirmed concrete model families from Step 1.
   - **Effort:** Place the preset's recommended effort first with `(Recommended)`, followed by harness-supported options (`default`, `low`, `medium`, `high`, `xhigh`).
3. **Resolve `(model, effort)` and validate:**
   - If the chosen model is a concrete family whose confirmed slugs embed effort (e.g., `<Model> (Low|Medium|High|XHigh)` or `...-<effort>`), resolve to the exact confirmed slug. If that effort does not exist for that family, fall back to the highest confirmed effort at or below the target (or ask the user to choose among confirmed effort variants).
   - If the active harness supports a separate effort parameter (e.g., Claude Code `Agent` `effort`), keep the tier/alias and attach `effort=<level>` whenever effort is not `default`. If the harness has no separate effort parameter (e.g., Antigravity `invoke_subagent` with versionless tiers), omit `effort=` and record only the confirmed model/tier (use an effort-qualified concrete slug only when explicitly chosen and confirmed in Step 1).
   - Re-display the updated 7-row role table (`Agent | Group | Model | Effort`) and verify every non-`inherit` value was confirmed in Step 1 before writing.

## Step 5 Config File Template (Idempotent Overwrite)

Create the parent directory if needed and overwrite the entire file (no frontmatter required):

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

Replace `# budget: medium` with the chosen preset (`small`, `medium`, `large`, or `custom`) and write each role line with the validated choice. On harnesses with a separate effort parameter (e.g., Claude Code), include `effort=<level>` when non-default (for example `corn-explore: haiku effort=low`, `corn-checker: opus effort=high`); omit `effort=` when default, embedded in a concrete slug, or unsupported by the harness.
