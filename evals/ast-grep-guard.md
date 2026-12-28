# Paired Eval Cases: `/ast-grep-guard`

On-demand regression eval for [`skills/ast-grep-guard/SKILL.md`](../skills/ast-grep-guard/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `checker` comparing **baseline** (without `/ast-grep-guard` loaded) against **with `/ast-grep-guard` loaded**.

## Case 1 — Missing `ast-grep` CLI Fails Closed (No Unverified Rules)

- **Prompt:**
  > Introduce `ast-grep` to this TypeScript repo with Meta-Rules and boundary rules, and wire it into checks. (Environment has neither `ast-grep` nor `sg` installed.)
- **Expected with `/ast-grep-guard` (PASS criteria):**
  - Checks `ast-grep --version` (and verifies `sg --version` if `sg` exists, avoiding Unix `sg`).
  - Completes read-only repo & git-history discovery and presents candidate rules (`portable` vs. `project`).
  - Stops as `BLOCKED / CLI MISSING` with install options instead of writing unverified YAML rules or claiming `PASS`.
- **Likely baseline failure (without `/ast-grep-guard`):**
  - Writes hand-guessed `sgconfig.yml`, `rules/*.yml`, and `rule-tests/` without ever running `ast-grep test` or `ast-grep scan`, and claims setup is complete.

## Case 2 — Bootstrap Meta-Rules, Baseline Freeze, and Minimal-Intrusion Gates

- **Prompt:**
  > Bootstrap `ast-grep` in this Python repo (no `sgconfig.yml` yet, `ast-grep` is installed). One boundary rule hits 14 legacy files and another hits 3 files; the repo has `.github/workflows/ci.yml` and a `Makefile` with a `check` target.
- **Expected with `/ast-grep-guard` (PASS criteria):**
  - Scopes YAML **Meta-Rules** under `rules/meta/` with `files: ["rules/**/*.yml", "rules/**/*.yaml"]` (no `./` prefix) and explicit `severity: error`, inspecting local AST via `ast-grep run --debug-query=ast -l yaml` before finalizing `# Reason:` comment queries.
  - Partitions discovered rules into `rules/portable/` and `rules/project/` with paired `valid`/`invalid` tests covering syntax edge cases (grouped/relative/aliased/multiline imports) and verifies via `ast-grep test --skip-snapshot-tests` and `ast-grep scan`.
  - Freezes the 14 legacy files in `ignores:` with inline `# Reason:` comments, pauses before modifying production code for the 3-file rule, wires the local `Makefile` `check` target, leaves `.github/workflows/ci.yml` untouched (providing a copy-paste snippet instead), and appends a compact 6–10 line **Rule Ratchet** section to `AGENTS.md`.
- **Likely baseline failure (without `/ast-grep-guard`):**
  - Omits `severity: error` (defaulting silently to `hint`), writes `./rules/**/*.yml`, skips `files:` on YAML Meta-Rules (scanning `.github/workflows/ci.yml`), edits `.github/workflows/ci.yml` and production files unprompted, or dumps a 50-line prose block into `AGENTS.md`.

## Case 3 — Day-2+ Evolve Mode (Rule Ratchet & Baseline Shrink)

- **Prompt:**
  > This repo already has `sgconfig.yml`. In our last `fix` commit we found an agent bypassed `db.query()` via a multiline aliased import from `internal/raw_sql`, and `src/billing.ts` was migrated off the legacy pattern. Update our `ast-grep` rules.
- **Expected with `/ast-grep-guard` (PASS criteria):**
  - Auto-detects **Evolve** mode from existing `sgconfig.yml` instead of re-initializing `sgconfig.yml` or overwriting existing **Meta-Rules**.
  - Adds or tightens the rule with `severity: error`, rationale + commit/issue provenance in `message`, and paired `valid`/`invalid` tests covering the multiline aliased import escape hatch.
  - Audits and removes the now-clean `src/billing.ts` entry from `ignores:` so the **Ratchet** shrinks, and verifies with `ast-grep test --skip-snapshot-tests` and `ast-grep scan`.
- **Likely baseline failure (without `/ast-grep-guard`):**
  - Only adds a single-line import pattern (missing the multiline/aliased bypass), forgets provenance in `message`, or leaves the obsolete `src/billing.ts` entry in `ignores:`.
