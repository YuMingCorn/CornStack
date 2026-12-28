---
name: ast-grep-guard
description: "Introduce and continuously evolve ast-grep structural rules with YAML Meta-Rules, paired valid/invalid tests, Ratchet baseline freezing, toolchain wiring, and Rule Ratchet guidance in AGENTS.md. Use only when the user types /ast-grep-guard."
argument-hint: "[optional path, commit range, or rule goal]"
disable-model-invocation: true
---

# ast-grep Guard (Rule Ratchet)

Introduce `ast-grep` to a codebase and maintain a **Rule Ratchet**: deterministic, zero-false-positive AST rules backed by YAML **Meta-Rules**, paired `valid`/`invalid` tests, one-way **Ratchet** baseline freezes, unified toolchain checks, and compact `AGENTS.md` guidance.

Reply in the user's language while preserving exact file paths, commands, and canonical English terms (`Ratchet`, `Rule Ratchet`, `Meta-Rule`, `Two-Way Door`, `One-Way Door`).

## Mode Detection & Options

Inspect the target repository root for `sgconfig.yml` first:

| Mode | Trigger | Behavior |
|---|---|---|
| **Bootstrap** | `sgconfig.yml` is absent (or user explicitly asks to initialize / re-discover) | Run Steps 1 to 4 end-to-end. |
| **Evolve** | `sgconfig.yml` already exists | Add or tighten rules from a recent `fix`, `refactor`, PR, or issue with paired tests, or audit and shrink existing `ignores:` baselines while keeping **Meta-Rules** and scans green. |

- Default scope is the current workspace root unless a target path or commit range is given.
- Read [`references/meta-rules-and-ast.md`](references/meta-rules-and-ast.md) before authoring **Meta-Rules** or writing language AST rules.
- Read [`references/rule-discovery-and-integration.md`](references/rule-discovery-and-integration.md) before mining git history, deciding minimal fixes vs. baseline freezes, wiring toolchains, or updating `AGENTS.md`.

## Autonomy & Safety Gates

- **Two-Way Doors (execute directly):** inspect repo structure and git history, scaffold `sgconfig.yml`, `rules/`, and `rule-tests/`, run `ast-grep run --debug-query=ast`, `ast-grep test`, and `ast-grep scan`, wire local unified lint/check scripts, and append the compact **Rule Ratchet** section to `AGENTS.md`.
- **Pause for user approval (One-Way Doors & production code edits):**
  1. **Missing `ast-grep` CLI:** if neither `ast-grep` nor `sg` (verified as `ast-grep` via `--version`, not Unix `sg`) is installed, complete read-only discovery, list candidate rules, report the missing CLI with install options, and stop. Never deliver unverified rules or claim `PASS` without live `ast-grep test` and `ast-grep scan` output.
  2. **Legacy violation fixes in production code:** freeze large violation counts with `# Reason:` in `ignores:` by default. When a rule hits only a few safe mechanical sites (`<= 5`), list the exact sites and proposed diff and pause for approval before editing production files (unless the user explicitly authorized fixing them up front).
  3. **Sensitive CI workflows & hooks:** do not edit `.github/workflows/`, `.gitlab-ci.yml`, or install Git/Agent hooks by default; include copy-pasteable integration snippets in the closing summary unless explicitly requested.

## Bootstrap Workflow (Steps 1–4)

### Step 1: Configure `ast-grep` and YAML Meta-Rules

1. Verify `ast-grep` CLI availability (`ast-grep --version`; if using `sg`, confirm `sg --version` prints `ast-grep`). If missing, run read-only discovery from Step 2, report candidates + install options, and stop as `BLOCKED / CLI MISSING`.
2. Inspect repository languages, module layout, and existing lint, formatter, and file-header conventions so new rules complement rather than duplicate existing linters.
3. Initialize `sgconfig.yml` (`ruleDirs: [rules]` and `testConfigs: [{ testDir: rule-tests }]`, plus `utilDirs` if shared utility rules are needed) and create `rules/meta/`, `rules/portable/`, `rules/project/`, and `rule-tests/`.
4. Author two blocking YAML **Meta-Rules** (`language: yaml`, `severity: error`, `files: ["rules/**/*.yml", "rules/**/*.yaml"]`) under `rules/meta/` per [`references/meta-rules-and-ast.md`](references/meta-rules-and-ast.md):
   - **Provenance & rationale:** every rule's `message` must state *why* the rule exists and cite provenance (a short commit hash like `[a1b2c3d]` or `#<num>` issue/PR reference).
   - **Documented ignores:** every `ignores:` entry must carry an inline `# Reason:` comment.
5. Run `ast-grep run --debug-query=ast -l yaml -p '<sample>'` against the installed CLI before finalizing **Meta-Rules** (comment attachment in `tree-sitter-yaml` varies across layouts and versions), then write paired `valid`/`invalid` tests under `rule-tests/` and confirm `ast-grep test --skip-snapshot-tests` passes (or `ast-grep test` if the repo already commits `__snapshots__/`).

Done when `sgconfig.yml`, `rules/meta/`, and their paired `rule-tests/` pass `ast-grep test` and `ast-grep scan` with zero false positives on rules that have no `ignores:` or carry valid `# Reason:` comments.

### Step 2: Discover Rules, Test Full AST Coverage, and Set Baselines

1. Follow [`references/rule-discovery-and-integration.md`](references/rule-discovery-and-integration.md) to mine module boundaries, existing docs/ADRs, and git history (`refactor`, `fix`, and recurring review defects) for high-certainty, zero-false-positive mechanical rules.
2. Partition rules strictly into:
   - `rules/portable/`: cross-repo reusable layering, boundary, and isolation rules.
   - `rules/project/`: repo-specific rules targeting recurring agent or codebase mistakes.
   - Skip subjective design trade-offs that cannot be decided mechanically.
3. For every rule, enforce all authoring invariants from [`references/meta-rules-and-ast.md`](references/meta-rules-and-ast.md):
   - Explicit `severity: error` for blocking rules (`severity` defaults to `hint` in `ast-grep` and will not fail CI).
   - `files` and `ignores` globs relative to `sgconfig.yml` with **no `./` prefix** (`ignores` is evaluated before `files`).
   - Full AST syntax coverage: grouped/nested imports, relative paths, re-export aliases, multiline formatting, and module-level attributes/decorators where applicable.
   - Paired `valid` and `invalid` test cases in `rule-tests/` covering every syntax variant and negative boundary.
4. Run `ast-grep test --skip-snapshot-tests` (or `ast-grep test` when snapshots are tracked) and `ast-grep scan`.
5. Resolve scan findings cleanly:
   - Zero violations: keep the rule active with no `ignores:`.
   - Few safe mechanical violations (`<= 5` sites): present exact `path:line` sites and proposed minimal fixes for user approval (or apply immediately if pre-authorized).
   - Larger legacy backlog: freeze existing offending files via `ignores:` with inline `# Reason:` comments so every new violation fails immediately while legacy debt is retired incrementally.

Done when every added rule passes both **Meta-Rules** and its paired `valid`/`invalid` tests, and `ast-grep scan` exits `0` on the repository.

### Step 3: Wire into the Automated Toolchain

1. Inspect the repository's unified local check/lint entry point (`package.json`, `Makefile`, `justfile`, `pyproject.toml`, `check.ps1`, etc.) per [`references/rule-discovery-and-integration.md`](references/rule-discovery-and-integration.md).
2. Add both `ast-grep test --skip-snapshot-tests` (matching the repo's snapshot policy) and `ast-grep scan` to the unified local check command so local runs and CI execute the identical gate.
3. Re-run the unified check command and confirm exit `0`.
4. Leave sensitive CI workflows and Git/Agent hooks untouched by default; prepare minimal copy-pasteable snippets for the closing summary.

Done when the unified local check command invokes both `ast-grep test` and `ast-grep scan` and exits `0`.

### Step 4: Integrate into `AGENTS.md` and Report

1. Append a concise **6–10 line** `ast-grep` section to the project's `AGENTS.md` (or active agent guide) using the template in [`references/rule-discovery-and-integration.md`](references/rule-discovery-and-integration.md): rule/test directories, check commands, and the **Rule Ratchet** invariant. Keep it compact so cold-start context does not bloat.
2. Re-run `ast-grep test` and `ast-grep scan` once after final edits to confirm a clean green state.

Done when `AGENTS.md` documents the **Rule Ratchet** cleanly and final verification output is captured verbatim.

## Evolve Workflow (Day-2+ Rule Ratchet)

When `sgconfig.yml` already exists:

1. **Add or tighten a rule** from a recent `fix`, `refactor`, or review finding (or `--from-history` commit range): place it in `rules/portable/` or `rules/project/`, verify `severity: error`, rationale + provenance in `message`, full AST variant coverage, and paired `valid`/`invalid` tests in `rule-tests/`.
2. **Audit and shrink `ignores:` baselines** when asked (or after touching an ignored file): check whether listed files no longer violate the rule and remove obsolete `ignores:` entries so the **Ratchet** only moves downward.
3. Run `ast-grep test --skip-snapshot-tests` (or repo command) and `ast-grep scan`, confirming exit `0`.

## Closing Summary Contract

Deliver four evidence-backed sections:

1. **Rules Added & Provenance:** table of `Rule ID | Bucket (meta/portable/project) | Provenance | Paired Tests`.
2. **Verification & Baseline Results:** verbatim `ast-grep test` and `ast-grep scan` exit codes/summaries, listing every minimal fix applied (or proposed) and every frozen `ignores:` entry with its `# Reason:`.
3. **Toolchain & `AGENTS.md` Integration:** exact local check command wired, summary of `AGENTS.md` addition, plus optional copy-paste snippets for CI workflows or Git/Agent hooks.
4. **Next Evolution Steps:** how to add/tighten rules during future `refactor`/`fix`/review work and shrink frozen `ignores:` baselines.
