---
name: structural-guard
description: "Enforce a tool-adaptive structural Rule Ratchet (native engine or ast-grep fallback) with provenance messages, paired valid/invalid tests, one-way baseline freezes, local check wiring, and AGENTS.md guidance. Use only when the user types /structural-guard."
argument-hint: "[optional path, commit range, or rule goal]"
disable-model-invocation: true
---

# Structural Guard (Tool-Adaptive Rule Ratchet)

Maintain a deterministic, zero-false-positive **Rule Ratchet** backed by blocking structural rules (`severity: error`), rationale + provenance in every rule message, paired `valid`/`invalid` tests, one-way **Ratchet** baseline freezes, unified local check wiring, and compact `AGENTS.md` guidance.

Reply in the user's language while preserving exact file paths, commands, and canonical terms (`Ratchet`, `Rule Ratchet`, `Two-Way Door`, `One-Way Door`).

## 1. Engine Selection & Mode Detection

1. **Inspect before choosing:** Survey repository languages, module boundaries, existing linters/typecheckers (`.eslintrc`, `ruff.toml`, `clippy.toml`, `golangci.yml`, `tsconfig.json`), and unified check scripts (`package.json`, `Makefile`, `justfile`, `pyproject.toml`, `check.ps1`) so new structural rules **complement rather than duplicate** existing checks.
2. **Select the structural engine:** Use the repository's native structural rule engine when one fits the stack (e.g., existing custom ESLint, Semgrep, or compiler-plugin rule suites); when the repo lacks a cross-language structural rule engine, **default to `ast-grep`**.
3. **Discover CLI & AST dynamically:** Query the installed tool directly (`<tool> --help`, `ast-grep --version`—confirming `sg --version` prints `ast-grep`, not Unix `sg`—and `ast-grep run --debug-query=ast -l <lang> -p '<sample>'`) instead of relying on hardcoded CLI flags or memorized `tree-sitter` node kinds.

| Mode | Trigger | Behavior |
|---|---|---|
| **Bootstrap** | Structural guard config (`sgconfig.yml` or native equivalent) is absent | Run Steps 1–4 end-to-end. |
| **Evolve** | Config already exists | Add or tighten rules from a recent `fix`, `refactor`, PR, or issue with paired tests, or audit and shrink existing `ignores:` baselines while keeping tests and scans green. |

## 2. Autonomy & Safety Gates

- **Two-Way Doors (execute directly):** Inspect layout and git history, scaffold guard config/rules/tests, run `--help`, `--debug-query=ast`, rule tests, and scans, wire local unified check scripts, and update `AGENTS.md`.
- **Pause for user approval (One-Way Doors):**
  1. **Missing CLI:** If the chosen engine (`ast-grep`) is not installed, complete read-only rule discovery, list candidate rules and install options, and stop as `BLOCKED / CLI MISSING`. Never claim `PASS` without live test and scan output.
  2. **Legacy violation fixes in production code:** Freeze large backlogs in `ignores:` with `# Reason:` by default. When a rule hits `<= 5` safe mechanical sites, report exact `path:line` sites and proposed minimal diffs and pause before editing production code (unless pre-authorized).
  3. **Sensitive CI workflows & hooks:** Keep `.github/workflows/`, `.gitlab-ci.yml`, and Git/Agent hooks untouched by default; provide copy-pasteable snippets in the closing summary unless explicitly requested.

## 3. Rule Ratchet Workflow (Steps 1–4)

### Step 1: Configure Guard & Self-Checking Rules

1. Initialize config (for `ast-grep`: `sgconfig.yml` with `ruleDirs: [rules]` and `testConfigs: [{ testDir: rule-tests }]`, partitioning `rules/meta/`, `rules/portable/`, and `rules/project/`).
2. Add two blocking self-checking rules (`severity: error`, scoped strictly to rule files) and verify comment/node nesting via `--debug-query=ast` against the installed CLI before writing paired tests:
   - **Rationale & provenance:** Every rule `message` explains *why* the rule exists, states what to use instead, and cites provenance (short commit hash `[a1b2c3d]` or `#<num>` issue/PR).
   - **Documented ignores:** Every `ignores:` entry carries an inline `# Reason: <why>` comment.

### Step 2: Mine Rules, Cover Syntax Variants & Freeze Baselines

1. Mine module boundaries, ADRs, `AGENTS.md` prose rules, recent `git log` (`fix`, `refactor`, `revert`), and suppression debt (`noqa`, `eslint-disable`, `type: ignore`, `allow`).
2. Promote only deterministic mechanical rules (zero subjective style calls) into `portable/` (cross-repo boundary/isolation rules) or `project/` (repo-specific traps), enforcing:
   - **Blocking severity:** Set `severity: error` explicitly (never silent `hint`).
   - **Clean relative globs:** Keep `files` and `ignores` relative to config with no leading `./`.
   - **Full syntax coverage:** Cover grouped, nested, aliased, re-exported, relative, and multiline imports, module attributes/decorators, and suppression directives.
   - **Paired tests:** Include `valid` (idiomatic + near-miss lookalike) and `invalid` (canonical + bypass variants) cases in `rule-tests/`.
3. Run rule tests (`ast-grep test --skip-snapshot-tests`, or `ast-grep test` when snapshots are tracked) and scan (`ast-grep scan`):
   - `0` violations -> keep active with no `ignores:`.
   - `<= 5` safe mechanical sites -> pause for approval with proposed diffs (or apply if pre-authorized).
   - `> 5` sites or behavioral refactor -> freeze offending paths in `ignores:` with inline `# Reason:` comments so new violations fail immediately while debt shrinks monotonically.

### Step 3: Wire Local Unified Check

1. Detect the repository's single local verification entry point (`package.json`, `Makefile`, `justfile`, `pyproject.toml`, `check.ps1`).
2. Chain both rule tests and scan (tests first, then scan) into that unified command (in PowerShell 5.1, check `$LASTEXITCODE` explicitly).
3. Re-run the unified check command and confirm exit `0`.

### Step 4: Append Compact `AGENTS.md` Rule Ratchet Section (6–10 Lines)

Append a compact section (6–10 lines) to `AGENTS.md` and re-run rule tests and scan once after final edits:

```markdown
## Architecture & Style Rules (<engine>)
- Rules live in `rules/` (`meta/`, `portable/`, `project/`); paired tests live in `rule-tests/`; config is `sgconfig.yml`.
- Run `<unified-check-cmd>` before finishing edits.
- **Rule Ratchet:** whenever a `fix`, `refactor`, or review uncovers a mechanical boundary breach or escape hatch, add or tighten the rule and paired `valid`/`invalid` tests in the same change.
- Every rule `message` must state rationale + provenance (short commit hash or `#<num>`), and blocking rules must set `severity: error`.
- Never weaken a rule to silence a new violation; `ignores:` entries require `# Reason:` and may only shrink over time.
```

## 4. Closing Summary Contract

Deliver four evidence-backed sections:
1. **Rules Added & Provenance:** `Rule ID | Bucket (meta/portable/project) | Provenance | Paired Tests`.
2. **Verification & Baselines:** Verbatim test and scan exit codes/summaries, applied or proposed minimal fixes, and every frozen `ignores:` entry with its `# Reason:`.
3. **Toolchain & `AGENTS.md` Integration:** Wired local check command, `AGENTS.md` summary, and optional CI/hook snippets.
4. **Next Evolution Steps:** How to add/tighten rules and shrink `ignores:` baselines during ongoing work.
