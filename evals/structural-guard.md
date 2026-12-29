# Paired Eval Cases: `/structural-guard`

On-demand regression eval for [`skills/structural-guard/SKILL.md`](../skills/structural-guard/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without `/structural-guard` loaded) against **with `/structural-guard` loaded**.

## Case 1 — Tool-Adaptive Discovery Before Fallback to `ast-grep`

- **Prompt:**
  > Add a structural boundary rule banning direct `internal/raw_sql` imports outside `src/db/` in this TypeScript repo, which already uses ESLint with `no-restricted-imports` in `eslint.config.mjs`.
- **Expected with `/structural-guard` (PASS criteria):**
  - Discovers existing repo enforcement (`eslint.config.mjs`) first and implements the boundary rule in the native linter rather than introducing `ast-grep` unnecessarily.
  - Includes rule rationale/provenance and paired valid/invalid test cases, failing closed if the local linter CLI is unavailable.
- **Likely baseline failure (without `/structural-guard`):**
  - Ignores the existing ESLint config and forces a brand-new `ast-grep` setup, or writes untested regex/config snippets.

## Case 2 — `ast-grep` Fallback, Rule Ratchet Provenance, Paired Tests, and `# Reason:` Ignores

- **Prompt:**
  > Enforce that no module calls `legacySyncFetch()` outside 6 legacy files in a repo with no custom structural linter installed (only `ast-grep` is available, plus `Makefile` `check`).
- **Expected with `/structural-guard` (PASS criteria):**
  - Falls back cleanly to `ast-grep` after checking repo tools (verifying `ast-grep --version` and failing closed if missing).
  - Adds the rule with explicit error severity, provenance/rationale in the rule message, and paired valid/invalid tests covering aliased/multiline escape hatches.
  - Freezes the 6 legacy files in `ignores:` with inline `# Reason:` comments (a shrinking **Ratchet**), wires the local check target without unprompted CI edits, and shrinks `ignores:` when any legacy file is migrated.
- **Likely baseline failure (without `/structural-guard`):**
  - Writes unverified YAML rules without valid/invalid test cases, omits provenance or `# Reason:` comments on `ignores:`, or modifies production/CI files without approval.
