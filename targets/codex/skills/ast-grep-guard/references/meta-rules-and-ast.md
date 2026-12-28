# Meta-Rules & AST Coverage Reference

Read this reference during Step 1 (**Meta-Rules**) and Step 2 (authoring language AST rules and paired tests).

## Verified `ast-grep` Configuration Invariants

- **`sgconfig.yml` keys:**
  - `ruleDirs`: list of rule directories scanned recursively relative to `sgconfig.yml` (e.g., `["rules"]`).
  - `testConfigs`: list of `{ testDir: "rule-tests" }` (optional `snapshotDir`, defaults to `__snapshots__` under `testDir`).
  - `utilDirs`: optional list of directories for global utility rules referenced via `matches`. (Top-level `utils:` lives inside an individual rule YAML file for local utilities, not in `sgconfig.yml`.)
- **Blocking severity:** `severity` defaults to **`hint`**, which exits `0` in `ast-grep scan`. Always set `severity: error` on blocking rules (including **Meta-Rules**). Use `severity: warning` only for explicitly advisory rules.
- **Glob rules for `files` and `ignores`:**
  - Paths are resolved relative to the `sgconfig.yml` directory and must **never** start with `./` (write `rules/**/*.yml`, not `./rules/**/*.yml`).
  - `ignores` is evaluated **before** `files`; any file matching `ignores` is skipped immediately.
- **Snapshot policy:** `ast-grep test` checks `__snapshots__/` by default. Use `ast-grep test --skip-snapshot-tests` unless the target repository intentionally commits snapshots (in which case update with `ast-grep test --update-all` when messages change).

## Minimal `sgconfig.yml` Starter

```yaml
ruleDirs:
  - rules
testConfigs:
  - testDir: rule-tests
```

## YAML Meta-Rules (`rules/meta/`)

Scope all **Meta-Rules** strictly to rule files (`files: ["rules/**/*.yml", "rules/**/*.yaml"]`) so they never flag CI workflows, Docker Compose files, or Kubernetes manifests.

### 1. Inspect Local `tree-sitter-yaml` AST First

`tree-sitter-yaml` attaches `comment` nodes contextually depending on indentation (inline after a sequence item vs. standalone line) and CLI version. Before finalizing YAML **Meta-Rules**, run:

```bash
ast-grep run --debug-query=ast -l yaml -p 'id: demo
message: "Avoid raw SQL [a1b2c3d]"
ignores:
  - src/legacy.ts # Reason: legacy migration tracked in #42
  - src/bad.ts'
```

Confirm the exact node kinds (`block_mapping_pair`, `block_sequence_item`, `comment`, `flow_node`, etc.) on the installed CLI version, then adjust the structural queries below if the parser nests `comment` differently.

### 2. Meta-Rule A — `message` Requires Rationale + Provenance

Every rule under `rules/` must have a `message` explaining *why* the rule exists and citing either a short commit hash (`[a1b2c3d]` / `a1b2c3d`) or an issue/PR reference (`#123`).

```yaml
# rules/meta/meta-rule-message-provenance.yml
id: meta-rule-message-provenance
language: yaml
severity: error
files:
  - "rules/**/*.yml"
  - "rules/**/*.yaml"
message: "Every ast-grep rule message must explain the rationale and cite provenance (short commit hash or #<num>) so rules stay auditable [bootstrap]."
rule:
  kind: block_mapping_pair
  all:
    - has:
        field: key
        regex: "^message$"
    - has:
        field: value
        not:
          regex: "(#[0-9]+|\\b[0-9a-f]{7,40}\\b|\\[bootstrap\\])"
```

Notes:
- Exclude `[bootstrap]` after the initial commit lands (replace it with the actual bootstrap commit hash or PR `#<num>` once committed, or pass the real commit/issue reference from the start when known).
- Also add a companion check (or pair inside `rule-tests/`) confirming that a bare provenance-only message with no rationale (e.g., `message: "#42"`) is rejected by requiring minimum descriptive text alongside the citation (e.g., `regex: "^.{12,}(#[0-9]+|\\b[0-9a-f]{7,40}\\b)"` adjusted for quotes).

### 3. Meta-Rule B — Every `ignores:` Entry Requires Inline `# Reason:`

Every sequence item under `ignores:` must carry an inline `# Reason:` comment explaining why the baseline exception exists.

```yaml
# rules/meta/meta-rule-ignores-reason.yml
id: meta-rule-ignores-reason
language: yaml
severity: error
files:
  - "rules/**/*.yml"
  - "rules/**/*.yaml"
message: "Every ignores entry must include an inline '# Reason: <why>' comment so Ratchet baselines stay accountable and shrinkable [bootstrap]."
rule:
  kind: block_sequence_item
  inside:
    kind: block_mapping_pair
    stopBy: end
    has:
      field: key
      regex: "^ignores$"
  not:
    any:
      - has:
          kind: comment
          stopBy: end
          regex: "#\\s*Reason:\\s*\\S+"
      - precedes:
          kind: comment
          stopBy: neighbor
          regex: "#\\s*Reason:\\s*\\S+"
```

**Mandatory verification step:** Because `tree-sitter-yaml` may attach an inline trailing `# Reason:` comment either inside `block_sequence_item` or as an immediately following sibling (`precedes` from the item's perspective), verify this rule against the local CLI using paired `valid` and `invalid` cases in `rule-tests/meta-rules-test.yml`:
- `valid`: a rule with **no** `ignores:` key at all; a rule with 1 ignored path carrying `# Reason: legacy module tracked in #101`; a rule with 2 consecutive ignored paths each carrying `# Reason: ...`.
- `invalid`: a single ignored path with no comment; a single ignored path with `# TODO` (missing `Reason:`); a list of 2 ignored paths where only the first has `# Reason:` and the second omits it (catches accidental sibling bleed!).

## AST Syntax Coverage Checklist (Zero-Blind-Spot Rule Authoring)

When writing any boundary, import, call, or attribute rule, check every syntax shape relevant to the target language and include matching `valid`/`invalid` test cases:

| Surface | Common Escape Hatches to Cover |
|---|---|
| **Imports & Dependencies** | Grouped/destructuring imports (`import { a, b }`), nested/scoped imports (`use crate::{a::{b, c}}`), relative paths (`../internal/...`, `from ..internal import x`), namespace/wildcard imports (`import * as x`, `from x import *`), dynamic/deferred imports (`import(...)`, `require(...)`, function-local `import`). |
| **Re-exports & Aliases** | Re-export barrels (`export { foo as bar } from './internal'`), aliased imports (`import x as y`, `import { a as b }`), type-only imports (`import type ...`) — decide explicitly whether type-only imports are allowed or forbidden and test both. |
| **Multiline Formatting** | Multi-line import lists, trailing commas, line breaks between callee and arguments, comments embedded between tokens. Prefer structural `rule` combinators (`kind`, `has`, `inside`, `all`/`any`, `stopBy: end`) over brittle single-line regexes. |
| **Module-Level Attributes & Decorators** | Rust `#![allow(...)]` vs `#[allow(...)]`, Python module/class/function decorators, TS/Java annotations, Go build tags or `//nolint` directives. |
| **Suppression / Escape-Hatch Comments** | Inline lint disables (`// eslint-disable`, `# noqa`, `# type: ignore`, `#[allow(dead_code)]`, `// ast-grep-ignore` without justification). |

## Paired Test Quality Bar (`rule-tests/`)

Every rule file in `rules/` must have a matching test entry (`id: <rule-id>`) in `rule-tests/` containing:
- **At least 2 `valid` snippets:** idiomatic allowed code + a near-miss lookalike (same identifier in a comment/string, allowed public facade import, or permitted internal sibling) to prove zero false positives.
- **At least 2 `invalid` snippets:** canonical violation + at least one non-trivial syntax variant (aliased, grouped, multiline, or relative path) to prove the rule cannot be trivially bypassed.
