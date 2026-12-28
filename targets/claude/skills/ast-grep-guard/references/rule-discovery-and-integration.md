# Rule Discovery, Baselines & Integration Reference

Read this reference during Step 2 (discovering rules & handling legacy findings), Step 3 (toolchain wiring), and Step 4 (`AGENTS.md` integration).

## Step 2: Discovering High-Certainty Mechanical Rules

Mine three primary sources before proposing any rule:

1. **Module structure & documentation:** top-level packages, public entrypoints vs. internal directories, ADRs, existing lint configs (`.eslintrc`, `ruff.toml`, `clippy.toml`, `golangci.yml`, `tsconfig.json`), and `AGENTS.md` prose rules that agents repeatedly violate.
2. **Git history (`refactor` and `fix` commits):** inspect recent commits to surface recurring mechanical mistakes and architectural boundary leaks:
   ```bash
   git log -n 80 --oneline --grep="fix" --grep="refactor" --grep="revert" --grep="lint"
   ```
   Follow up on recurring themes with `git show --stat <hash>` to confirm whether the failure has a deterministic AST signature.
3. **Existing suppression & escape-hatch debt:** scan for recurring workarounds (raw env/config reads outside owning modules, direct DB/FS/network calls bypassing service layers, untyped escape hatches, bare error swallowing, forbidden deep imports).

### Rule Selection Filter (Zero-False-Positive Bar)

Promote a candidate into `rules/` **only** when all three hold:
- **Deterministic AST signature:** a syntax tree query decides pass/fail unambiguously without runtime state or semantic guesswork.
- **Not already enforced:** do not duplicate checks that existing typecheckers or linters (`tsc`, `ruff`, `clippy`, `go vet`) already block with equal precision.
- **Actionable fix path:** the `message` tells a developer or agent *what to use instead* and cites the exact commit hash or `#<num>` issue/PR.

Skip subjective design trade-offs (naming aesthetics, function length judgment calls, speculative abstractions).

### Two-Bucket Classification

| Directory | Owns | Examples |
|---|---|---|
| `rules/portable/` | Cross-repo reusable layering, boundary, and isolation rules (transferable with only path/module globs adjusted) | Forbid domain layer importing HTTP/UI/DB drivers; forbid deep imports bypassing module public entrypoints; confine raw `os.environ` / `process.env` reads to the config module; forbid bare suppression directives without reason. |
| `rules/project/` | Repo-specific rules targeting recurring agent or team mistakes grounded in this codebase's history | Forbid calling a deprecated internal helper instead of the safe wrapper; enforce project-specific transaction/context wrapper; block known recurring agent hallucinations in this repo's API surface. |

## Legacy Violations: Minimal Fix vs. Ratchet Baseline Freeze

After `ast-grep test` passes and `ast-grep scan` runs on the codebase:

1. **0 violations:** activate the rule cleanly with no `ignores:`.
2. **Few safe mechanical violations (`<= 5` sites):**
   - Verify each site is a pure mechanical replacement with no behavioral risk.
   - List `path:line` and the proposed minimal diff, and **pause for user confirmation** before modifying production source files (unless the user already authorized minimal fixes up front).
   - After approved fixes, re-run the project's test suite and `ast-grep scan` to confirm exit `0`.
3. **Larger legacy backlog (`> 5` sites or non-trivial behavioral refactor):**
   - Freeze the current offending file paths under the rule's `ignores:` (relative to `sgconfig.yml`, no `./` prefix).
   - Attach an inline `# Reason:` comment to every ignored entry (e.g., `# Reason: legacy baseline frozen at <short-hash>; tracked in #<num>`).
   - Confirm `ast-grep scan` exits `0` immediately so **every new violation is blocked on day one** while legacy entries shrink over time.

## Step 3: Minimal-Intrusion Toolchain Integration

### Local Unified Check Command (Apply Directly)

Detect the repo's single source of truth for local verification and wire both commands in order (tests first, then scan):

```bash
ast-grep test --skip-snapshot-tests && ast-grep scan
```

*(Omit `--skip-snapshot-tests` only if the repository intentionally tracks `__snapshots__/`.)*

Common local wiring targets:
- **Node/TS (`package.json`):** add `"lint:ast": "ast-grep test --skip-snapshot-tests && ast-grep scan"` and invoke it from the existing `"check"` / `"lint"` script.
- **Python (`Makefile` / `justfile` / `noxfile.py` / `pyproject.toml` task runner):** add an `ast-grep` target chained into the unified `check` / `lint` recipe.
- **Go / Rust (`Makefile` / `justfile` / `cargo-make` / PowerShell `check.ps1`):** append the two commands to the unified check target (in Windows PowerShell 5.1, check `$LASTEXITCODE` instead of `&&`).

### Optional CI & Hook Snippets (Report Only — Do Not Edit by Default)

Do **not** modify `.github/workflows/`, `.gitlab-ci.yml`, `.pre-commit-config.yaml`, or `.git/hooks/` unless the user explicitly asked for it. Instead, provide a tailored copy-pasteable snippet in the closing summary, for example:

- **CI job step:** install `ast-grep` (pinned version or ecosystem action) and run the exact unified local check command (or `ast-grep test --skip-snapshot-tests && ast-grep scan`).
- **Pre-commit / Git hook (optional):** run `ast-grep scan` on staged/changed files and `ast-grep test --skip-snapshot-tests` when `rules/` or `rule-tests/` change.
- **Agent hook (optional):** run `ast-grep scan` on edited files in a post-edit or pre-commit agent hook for instant feedback.

## Step 4: Compact `AGENTS.md` Snippet (6–10 Lines)

Append or merge a compact section into the target repo's `AGENTS.md` (do not duplicate long rule explanations that already live in `rules/*.yml` `message` fields):

```markdown
## Architecture & Style Rules (`ast-grep`)
- Rules live in `rules/` (`meta/`, `portable/`, `project/`); paired tests live in `rule-tests/`; config is `sgconfig.yml`.
- Run `ast-grep test --skip-snapshot-tests` and `ast-grep scan` (or `<unified-check-cmd>`) before finishing edits.
- **Rule Ratchet:** whenever a `refactor`, `fix`, or review uncovers a mechanically checkable boundary breach or escape hatch, add or tighten the rule and paired `valid`/`invalid` tests in the same change.
- Every rule `message` must explain the rationale and cite provenance (short commit hash or `#<num>`), and blocking rules must set `severity: error`.
- Never weaken a rule to silence a new violation; `ignores:` entries require an inline `# Reason:` comment and may only shrink over time.
```

Replace `<unified-check-cmd>` with the actual local command wired in Step 3.
