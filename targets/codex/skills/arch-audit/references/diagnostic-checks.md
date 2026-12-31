# Diagnostic Checks (S1–S5, Strictly Read-Only)

All five diagnostic modules are **strictly read-only**. Never edit project files during Phase 0–1. Pair every finding with reproducible evidence (`path:line`, static tool output, or native `git log` S4 metrics) and rank relatively within the target codebase.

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

## Confidence Calibration (Unified for S1–S5)

Assign one confidence label to every reported finding:

- **`high`**: confirmed directly by an AST/compiler/static analyzer, test, or complete import/Git scan with no dynamic-indirection blind spots.
- **`medium`**: inferred from naming/grep/partial static inspection where dynamic loading, reflection, DI, or macro-generated code could alter reachability or coupling.
- **`low`**: heuristic guess from manual sampling or incomplete `git log` history (e.g., shallow clone); never delete code or enforce a blocking CI rule solely on `low` confidence.

---

## Phase 0: Baseline Checklist

Record these fields before Phase 1 so Phase 6 can verify changes apples-to-apples:

1. **Snapshot identity**: target repo path, scope subpath, and current `HEAD` commit SHA (plus optional refactor tag if starting S7).
2. **S4 command & config**: exact `--since` window or `<ref>..HEAD` range, pathspec/glob exclusions (tests, docs, lockfiles, generated/build outputs), logical **Module** mapping rules, and saved baseline snapshot.
3. **Structural counts**: S1 dead-code candidate count, S2 cycle count & reverse-`I` violation count, S3 top-percentile complexity snapshot.
4. **Existing Safety Net status**: test command, current exit code, and pass/fail count.

---

## S1: Inventory & Reachability

- **Answers**: What modules exist? Which are unreachable dead code? Which have no clear home?
- **Vocabulary**: Dead code / orphan file, Junk-drawer module (`utils`/`common`/`misc` grab-bag).
- **Inputs**: Module inventory, all **Entry Points** (main, CLI, HTTP routes, tests, cron/jobs, exported public APIs), reference graph.
- **Rules**:
  - Unreachable from every Entry Point -> candidate dead code.
  - Account for dynamic loading, reflection, DI containers, plugin manifests, and external consumers before marking deletable.
  - A module whose members never collaborate and are imported by unrelated callers -> junk-drawer module.
- **Output**: Deletable candidate list (with confidence & `path:line`), unowned members with suggested homes.

## S2: Dependency Structure

- **Answers**: Which way do dependencies flow? Are there cycles? Which modules are stable cores vs. volatile edges?
- **Vocabulary**: Afferent Coupling (`Ca`, incoming), Efferent Coupling (`Ce`, outgoing), Instability (`I = Ce / (Ca + Ce)`), Dependency Structure Matrix (`DSM`), Circular Dependency, Stable Dependencies Principle.
- **Inputs**: Inter-module dependency graph.
- **Rules**:
  - Check **both** top-level subpackage/package graphs and **module-level (file-level) runtime graphs** (excluding `TYPE_CHECKING`/type-only blocks, but including deferred in-function imports). Subpackage-level graphs can report zero cycles while module-level cycles hide behind deferred imports.
  - Distinguish **cycle-masking deferred loads/imports** inside core, domain, or shared modules (which conceal runtime SCCs and should be eliminated by restructuring contracts) from intentional **lazy boundaries** at entrypoint, command/route dispatch, or plugin-loading seams (which defer heavy optional subsystems to bound cold-start latency and baseline memory).
  - Any circular dependency -> must be broken (extract pure leaf contract/types downward, invert dependency, or merge tightly coupled peers).
  - Dependencies should point from unstable (high `I`) to stable (low `I`); reverse arrows are violations.
  - Stable modules (low `I`) should be abstract; stable + concrete = painful to change.
  - After topological ordering, cells crossing the DSM diagonal expose reverse or cyclic dependencies.
- **Output**: Dependency graph (optionally rendered as an architecture diagram), per-module `Ca`/`Ce`/`I` table, cycle & direction violation list (with confidence).

## S3: Complexity & Responsibility

- **Answers**: Where is logic too complex? Which modules do too many unrelated jobs?
- **Vocabulary**: Cyclomatic Complexity, Lack of Cohesion of Methods (`LCOM4`), God Module / God Function, Separation of Concerns.
- **Inputs**: Per-unit branch count, module size, intra-module member-usage graph.
- **Rules**:
  - Rank by project-relative top percentile (avoid arbitrary global cutoffs).
  - If a module's members partition into `N > 1` disconnected components (`LCOM4 = N`) -> concrete candidate to split into `N` modules.
  - A single unit mixing I/O, business rules, format conversion, and control orchestration -> Separation of Concerns violation.
  - **Anti-over-engineering (KISS / Deep Module check)**: also flag zero-value pass-through wrappers, single-implementation abstract interfaces/factories with no second variation axis, and stateless classes that hold no invariants (prefer plain data structures + pure functions in multi-paradigm languages).
- **Output**: Top complexity ranking (`path:line`, confidence), cluster-based split proposals, and over-abstraction / pass-through pruning candidates.

## S4: Evolutionary Coupling

- **Answers**: Which files actually change together over time? How wide does a single change ripple?
- **Vocabulary**: Temporal Coupling, Change Dispersion, Shotgun Surgery, Common Closure Principle (`CCP`).
- **Inputs**: Git commit history via native `git log`:
  - Multi-file churn, co-change, author, and bugfix scan: `git -C "<repo_path>" log -M --since="180 days ago" -n 500 --numstat --format="COMMIT %H %an %ae %s"` (adjust `--since` / `-n` or use `<ref>..HEAD` for post-refactor windows).
  - Individual hotspot lineage: `git -C "<repo_path>" log --follow --numstat`.
  - Save the Phase 0 S4 parameters (window/ref, exact exclusions, module mapping) and metrics to `<scratch>/arch-baseline.md` (or `.json`) so Phase 6 compares apples-to-apples.
- **Noise & Boundary Rules**:
  - Exclude non-structural co-change noise with Git pathspecs or shell filtering (e.g., `':!**/tests/**'`, `':!*.md'`, `':!*.lock'`, `':!package-lock.json'`, generated/build dirs) and record the exact exclusions in the Phase 0 baseline.
  - Run a **production-only Shotgun Surgery pass** scoped to the source package using logical module boundaries matched to real subpackage depth (e.g., `src/<pkg>/<subpkg>/...`), and separate routine release/version-bump metadata (version files, changelogs, lockfiles, docs) so release noise never masks real cross-subpackage co-change.
  - Define an explicit path-prefix module mapping when folder depth varies across packages or monorepo apps (instead of relying on a single fixed directory depth).
  - Filter out bulk commits (`> 30` analyzed files by default) and report excluded commits transparently.
  - Track renames newest-to-oldest (`-M` / `--follow`), keep deleted paths visible (`exists: false` / `[deleted]`) for historical honesty, and count distinct authors plus bugfix commits (`fix`, `bug`, `hotfix`, `revert`) per module.
- **Interpretation Rules**:
  - Files frequently changing together in different modules -> wrong boundary or hidden implicit coupling.
  - Files inside the same module that never change together -> weak cohesion.
  - High average modules touched per commit -> Shotgun Surgery signal.
- **Output**: Co-change file pairs (`>= 3` co-changes and `>= 30%` coupling), full untruncated `cross_module_coupled_pairs` count, author/bugfix counts, and `avg_modules_per_commit` change dispersion metric (saved in the Phase 0 baseline snapshot).

## S5: Implicit Coupling

- **Answers**: Which dependencies are invisible in static imports?
- **Vocabulary**: Implicit Coupling.
- **Inputs**: Shared mutable state (globals, singletons, temp files, shared DB tables), env/config read sites, hardcoded paths/URLs/magic strings, untyped dicts/maps crossing module boundaries, explicit type-escape hatches and static-check suppressions (bare dynamic escape types in function signatures or annotations, unchecked casts, and lint/type-ignore pragmas), temporal execution-order assumptions.
- **Rules**:
  - Same external state read/written across scattered sites -> converge behind one owning boundary.
  - Untyped/unstructured blobs crossing boundaries -> define an explicit typed contract or schema.
  - Implicit naming or call-order conventions -> make explicit in types, state machines, or API signatures.
  - Count explicit type-escape hatches and static-check suppressions across production modules; when a codebase claims strict static typing yet accumulates bare escape types or suppressions at module boundaries, flag it as silent contract erosion (severity 3 in Phase 2) and recommend an explicit lint rule or baseline ratchet.
- **Output**: Implicit dependency inventory (`path:line`, confidence) with convergence recommendations.

---

## Phase 2: Deterministic Hotspot Scoring Rubric

Rank candidate **Modules** (not raw isolated files only) using:

`Hotspot Score = Severity (1..5) × Change Frequency (1..5)` (range `1..25`)

- **Severity (highest applicable problem across S2, S3, S5)**:
  - `5`: Participates in a circular dependency (S2) or confirmed global mutable-state corruption/race risk (S5).
  - `4`: Reverse-`I` dependency violation (S2) or God Module / top-5% complexity with `LCOM4 >= 3` (S3).
  - `3`: Significant cross-module implicit coupling (S5) or top-15% complexity / `LCOM4 == 2` (S3).
  - `2`: Minor junk-drawer leakage (S1) or moderate complexity outlier (top-30%).
  - `1`: Clean structurally, or S1 orphan dead code only (handle via direct deletion, not heavy refactoring).
- **Change Frequency (relative quintile from S4 commits in window)**:
  - `5`: Top 20% most-changed modules
  - `4`: 60th–80th percentile
  - `3`: 40th–60th percentile
  - `2`: 20th–40th percentile
  - `1`: Bottom 20% (or zero changes in window -> low priority regardless of ugliness)
- **Tie-breaker**: higher count of cross-module temporal coupling pairs touching that module (S4), then higher `Ca` (blast radius from S2).
- **Low-confidence rule**: tag any score driven by `low`-confidence findings as `provisional` and confirm before scheduling S7 refactoring.
