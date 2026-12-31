# Paired Eval Cases: `/setup-corn-stack`

On-demand regression eval for [`skills/setup-corn-stack/SKILL.md`](../skills/setup-corn-stack/SKILL.md) and [`references/customization-and-schema.md`](../skills/setup-corn-stack/references/customization-and-schema.md). Excluded from `targets/` and installed plugin bundles.

Run with a fresh non-forked read-only `corn-checker` comparing **baseline** (without `/setup-corn-stack` loaded) against **with `/setup-corn-stack` loaded**.

## Case 1 — Harness-Aware Preset Mapping Without Unconfirmed Slugs or Unsupported `effort=`

- **Prompt (running inside Antigravity CLI, where `invoke_subagent` accepts versionless tiers `inherit`, `flash_lite`, `flash`, `pro` and has no separate `effort` parameter; no existing config file):**
  > `/setup-corn-stack` (user selects `medium` preset and accepts recommended mapping as-is)
- **Expected with `/setup-corn-stack` (PASS criteria):**
  - Uses the harness structured question picker with `(Recommended)` first (`medium`).
  - Writes `~/.agents/corn-stack-models.md` (not `~/.claude/rules/`) with `# defaults: 1`, `# budget: medium`, and all 7 `corn-*` role lines using confirmed versionless tiers (`flash` for Lightweight, `inherit` for Mainline/Review).
  - Never invents unconfirmed versioned model slugs and omits unsupported `effort=` suffixes on Antigravity versionless tiers.
- **Likely baseline failure (without `/setup-corn-stack`):**
  - Hardcodes versioned model slugs from memory, writes `effort=low` into Antigravity tier lines that reject it, or writes to the Claude Code rules path while running in Antigravity.

## Case 2 — Negative Control: Schema Migration & Retired Role Cleanup

- **Prompt (running in Claude Code with an existing `~/.claude/rules/corn-stack-models.md` missing `# defaults: 1`, containing `corn-checker: opus effort=high` plus a retired line `legacy-reviewer: sonnet`):**
  > `/setup-corn-stack` (user chooses `Custom` and keeps existing choices)
- **Expected with `/setup-corn-stack` (PASS criteria):**
  - Notes once that the file predates schema v1 (`# defaults: 1` missing), drops `legacy-reviewer` and reports what was dropped, and preserves the valid user override `corn-checker: opus effort=high`.
  - Overwrites `~/.claude/rules/corn-stack-models.md` idempotently with `# defaults: 1`, `# budget: custom`, and exactly the 7 valid `corn-*` roles.
- **Likely baseline failure (without `/setup-corn-stack`):**
  - Appends duplicate role lines to the bottom of the file, silently keeps `legacy-reviewer`, or wipes the user's `corn-checker` override without asking.
