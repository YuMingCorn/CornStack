# Diagnostic Checks (S1–S5, Strictly Read-Only)

All five diagnostic modules are **strictly read-only**. Never edit project files during Phase 1. Pair every finding with reproducible evidence (`path:line`, tool output, or `git_hotspots.py` metrics) and rank relatively within the target codebase.

---

## Ecosystem Tool Preference (Pick What Fits the Repo)

Prefer real static/CLI tools installed in the target ecosystem before falling back to manual read-only subagent inspection (when falling back, tag confidence as `medium` or `low`):

| Ecosystem | S1 Dead Code | S2 Dependency Graph / Cycles | S3 Complexity / Cohesion |
|---|---|---|---|
| **Python** | `vulture`, `ruff` | `pydeps`, `import-linter`, AST import scan | `radon cc`, `xenon`, `ruff C901` |
| **JS / TS** | `knip`, `ts-prune` | `madge --circular`, `dependency-cruiser` | `eslint complexity`, `biome` |
| **Go** | `deadcode`, `staticcheck` | `go list -deps`, `goda` | `gocyclo`, `golangci-lint` |
| **Rust** | `cargo clippy`, `cargo udeps` | `cargo tree`, `cargo-modules` | `clippy::cognitive_complexity` |
| **Any Git Repo** | Static reachability from Entry Points | Explicit import/include matrix | Branch/size/member-graph audit |

---

## S1: Inventory & Reachability

- **Answers**: What modules exist? Which are unreachable dead code? Which have no clear home?
- **Vocabulary**: Dead code / orphan file, Junk-drawer module (`utils`/`common`/`misc` grab-bag).
- **Inputs**: Module inventory, all **Entry Points** (main, CLI, HTTP routes, tests, cron/jobs, exported public APIs), reference graph.
- **Rules**:
  - Unreachable from every Entry Point -> candidate dead code.
  - Account for dynamic loading, reflection, DI containers, plugin manifests, and external consumers -> confirm before marking deletable (assign confidence: `high` / `medium` / `low`).
  - A module whose members never collaborate and are imported by unrelated callers -> junk-drawer module.
- **Output**: Deletable candidate list (with confidence & `path:line`), unowned members with suggested homes.

## S2: Dependency Structure

- **Answers**: Which way do dependencies flow? Are there cycles? Which modules are stable cores vs. volatile edges?
- **Vocabulary**: Afferent Coupling (`Ca`, incoming), Efferent Coupling (`Ce`, outgoing), Instability (`I = Ce / (Ca + Ce)`), Dependency Structure Matrix (`DSM`), Circular Dependency, Stable Dependencies Principle.
- **Inputs**: Inter-module dependency graph.
- **Rules**:
  - Any circular dependency -> must be broken (extract shared contract, invert dependency, or merge tightly coupled peers).
  - Dependencies should point from unstable (high `I`) to stable (low `I`); reverse arrows are violations.
  - Stable modules (low `I`) should be abstract; stable + concrete = painful to change.
  - After topological ordering, cells crossing the DSM diagonal expose reverse or cyclic dependencies.
- **Output**: Dependency graph (optionally rendered as an architecture diagram), per-module `Ca`/`Ce`/`I` table, cycle & direction violation list.

## S3: Complexity & Responsibility

- **Answers**: Where is logic too complex? Which modules do too many unrelated jobs?
- **Vocabulary**: Cyclomatic Complexity, Lack of Cohesion of Methods (`LCOM4`), God Module / God Function, Separation of Concerns.
- **Inputs**: Per-unit branch count, module size, intra-module member-usage graph.
- **Rules**:
  - Rank by project-relative top percentile (avoid arbitrary global cutoffs).
  - If a module's members partition into `N > 1` disconnected components (`LCOM4 = N`) -> concrete candidate to split into `N` modules.
  - A single unit mixing I/O, business rules, format conversion, and control orchestration -> Separation of Concerns violation.
- **Output**: Top complexity ranking (`path:line`), cluster-based split proposals.

## S4: Evolutionary Coupling

- **Answers**: Which files actually change together over time? How wide does a single change ripple?
- **Vocabulary**: Temporal Coupling, Change Dispersion, Shotgun Surgery, Common Closure Principle (`CCP`).
- **Inputs**: Git commit history via `scripts/git_hotspots.py` (or native `git log --numstat` fallback).
- **Rules**:
  - Files frequently changing together in different modules -> wrong boundary or hidden implicit coupling.
  - Files inside the same module that never change together -> weak cohesion.
  - High average modules touched per commit -> Shotgun Surgery signal.
  - Exclude bulk formatting / mass-rename commits (> 30 files by default) and report the excluded count transparently.
- **Output**: Co-change file pairs, change dispersion metric (saved as baseline), and **Hotspot** table combining S3 problem severity with S4 change frequency.

## S5: Implicit Coupling

- **Answers**: Which dependencies are invisible in static imports?
- **Vocabulary**: Implicit Coupling.
- **Inputs**: Shared mutable state (globals, singletons, temp files, shared DB tables), env/config read sites, hardcoded paths/URLs/magic strings, untyped dicts/maps crossing module boundaries, temporal execution-order assumptions.
- **Rules**:
  - Same external state read/written across scattered sites -> converge behind one owning boundary.
  - Untyped/unstructured blobs crossing boundaries -> define an explicit typed contract or schema.
  - Implicit naming or call-order conventions -> make explicit in types, state machines, or API signatures.
- **Output**: Implicit dependency inventory (`path:line`) with convergence recommendations.
