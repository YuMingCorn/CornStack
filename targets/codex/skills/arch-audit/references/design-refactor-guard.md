# Boundary Design, Safe Refactoring & Guardrails (S6–S8)

Use S6 during **Phase 3 (Design)** while still read-only. Execute S7 (**Phase 4**) and S8 (**Phase 5**) only after the user explicitly approves the migration plan.

---

## S6: Boundary Design (Read-Only Proposal)

- **Answers**: How should the system's modules be cut, encapsulated, and documented?
- **Vocabulary**: High Cohesion, Low Coupling, Layer Slicing (by tech), Feature Slicing (by domain/capability), Colocation, Public Surface & Encapsulation, Explicit Boundary Contract, Composition Root, Deep Module, Over-engineering.
- **Inputs**: Completed S1–S5 diagnostic reports and Phase 2 Hotspot ranking.
- **Design Rules**:
  - **Common Closure Principle**: things that change together (proven by S4 co-change data after noise exclusion) belong in the same module.
  - **Default to Feature Slicing**: slice by domain/capability by default; use pure technical layers only for small repos or genuinely cross-cutting infrastructure.
  - **Colocation**: keep helpers used in one place next to their caller; promote to shared modules only when multiple independent callers genuinely share the concept.
  - **Explicit Boundary Contract**: replace untyped cross-boundary maps (e.g., `dict[str, Any]`) and scattered path/env literals with typed contracts behind a single owning boundary. Break cycles by pushing pure value types or stateless primitives downward into leaf modules rather than adding deferred imports or mutable global registries.
  - **Composition Root Separation**: when an entrypoint exhibits cross-subpackage Shotgun Surgery alongside high orchestration complexity, separate dependency wiring and process lifecycle teardown from interactive UI or domain logic.
  - **Public Surface & Deep-Import Boundary**: define one explicit public entry per **Module** and forbid external callers from importing private internals:
    - **JS / TS**: `index.ts` barrel / `package.json#exports` + `dependency-cruiser` or `no-restricted-imports`.
    - **Go**: `internal/` packages (enforced natively by the Go compiler).
    - **Python**: `__all__` / public facade module + `import-linter` forbidden contracts targeting `._internal` or private submodules.
    - **JVM / C#**: package-private / `internal` visibility + `ArchUnit` / `NetArchTest`.
    - **Any repo**: explicit path-prefix boundary rule in a repo-local check script.
  - **No Zero-Value Layers**: every layer must justify its existence; pass-through wrappers that only forward calls should be deleted via dead-code pruning.
  - **Respect Stability Direction**: dependencies in the target design must obey S2 (`unstable -> stable`, zero cycles).
  - **Quantifiable Design-Principle Translation (Never Audit Abstract Slogans)**: do *not* audit SOLID / KISS / OOP as subjective checklists (abstract slogans invite over-abstraction such as single-implementation interfaces and wrapper sprawl). Enforce their concrete, measurable signals instead:
    - **SRP** -> `LCOM4 <= 1`, bounded cyclomatic complexity, and low cross-module Shotgun Surgery.
    - **DIP / OCP** -> zero dependency cycles, separated Composition Root, and abstract interfaces/protocols *only* at seams with 2+ real variation axes.
    - **KISS** -> no single-implementation pass-through wrappers or empty abstraction layers; flat control flow (early returns, capped nesting/CC).
    - **OOP / Encapsulation** -> use classes when owning mutable state or invariants; prefer plain data structures + pure functions for stateless transforms; ban cross-module private-member access.
  - **Three-Question Design Review (before approving S6)**:
    1. *Are boundaries explicit?* (typed contracts at module edges, no raw untyped maps/dicts leaking across)
    2. *Are modules deep?* (simple interface hiding real complexity, not fragmented thin pass-throughs)
    3. *How many files change for the next feature of the same kind?* (> 3 files signals a missing seam)
  - **ADR Trigger (3-Gate Rule)**: propose writing an Architecture Decision Record (`docs/adr/NNNN-<slug>.md`) **only** when all three are true:
    1. **Hard to reverse**: meaningful future cost to undo the boundary or dependency rule.
    2. **Surprising without context**: a future reader or agent would reasonably ask "why is it split this way?"
    3. **Real trade-off**: genuine alternatives existed and one was chosen for documented reasons.
- **Output**: Target structure (optionally rendered as an architecture diagram), `Current -> Target` mapping table, public-surface contract per module, ADR candidates (if 3-gate met), and a phased migration plan ordered by Hotspot ROI. **Pause here for explicit user approval.**

---

## S7: Safe Refactoring (Execution Layer)

- **Answers**: How do we reach the approved target structure without breaking observable behavior?
- **Rules**:
  - **Safety Net first**: before editing production code, verify critical behaviors have executable tests or comparable golden outputs. Run a static test-suite audit on existing tests to eliminate mocked-SUT false confidence; if no Safety Net exists, build characterization tests first.
  - **One change kind per batch**: separate **move**, **rename**, **split**, and **delete** into distinct, independently verifiable, revertible steps.
  - **Batch diff scope check**: after each batch, inspect `git diff --stat` (and diff content) to verify it contains *only* the declared change kind (e.g., a pure move/rename batch must carry zero business-logic edits).
  - **Fast static gate after every split/move**: immediately after extracting or moving code between files, run an undefined-name and unused-import check across all touched files (e.g., `ruff check --select F821,F401` in Python, `tsc --noEmit` in TS, `go vet` in Go) *before* slower integration/E2E suites so dropped imports fail in < 1s.
  - **Canonical execution order**:
    1. Delete confirmed dead code (S1)
    2. Break circular dependencies (S2)
    3. Converge implicit coupling behind explicit contracts (S5)
    4. Split god modules / disconnected LCOM4 clusters (S3)
    5. Move modules to their new feature boundaries (S6)
  - **Independent verification**: verify every batch with independent verification (at minimum a fresh read-only review running real checks, plus live black-box end-to-end verification on persistence/concurrency/auth/public boundaries).
- **Output**: Sequence of small, behavior-preserving commits/diffs, each paired with raw verification evidence.

---

## S8: Architecture Guardrails (CI Fitness Functions)

- **Answers**: How do we prevent **Architectural Drift** continuously after (or even before) refactoring?
- **Vocabulary**: Architecture Fitness Function, Ratchet, Waiver.
- **Core Enforcement Rules**:
  - Encode S2 dependency directions, S6 public-surface / deep-import bans, cycle bans, and agreed complexity caps as tiered automated PR-gate checks (`import-linter`, `dependency-cruiser`, `ArchUnit`, `golangci-lint`, or a lightweight repo-local script checking import/path rules):
    1. **Zero module-level (file-level) runtime cycles** (Tarjan SCC across all source files, not only top-level subpackages).
    2. **Explicit boundary confinement** (forbidden upward/cross-boundary imports, cross-module private-symbol bans, env/path access confined to owning boundaries).
    3. **Hotspot complexity ratchets** (prevent refactored god functions/modules from regressing).
    4. **Startup-budget pairing** (whenever a refactor or eager-load guardrail hoists deferred loads onto entrypoint-reachable paths, pair it with a cold-start latency and baseline memory regression check so structural cleanup does not silently degrade startup performance).
  - Every rule must include a one-line explanation of *why* it exists (and link to its ADR when one exists).
- **Ratchet-First Adoption (Brownfield / Day-1 CI)**:
  - Never block CI adoption waiting for S7 to hit zero legacy violations.
  - Freeze existing violations into a committed baseline file (e.g., `arch-baseline.json` or tool-native baseline/ignore list).
  - CI **fails immediately** on any *new* cycle, *new* forbidden cross-boundary / deep import, or *new* complexity breach.
  - When a legacy violation is fixed, shrink the baseline in the same PR so the ceiling only moves **down**, never up.
- **Expiring Waiver Registry (Exceptions)**:
  - Intentional temporary exceptions must never use silent global disables (`eslint-disable` without metadata).
  - Register every waiver with this exact structured schema (JSON, YAML, or checked table):
    - `rule`: exact fitness-function rule ID
    - `target`: affected module or path pattern
    - `owner`: person or team responsible for retiring it
    - `reason`: concrete justification (one sentence)
    - `expires_at`: ISO date (`YYYY-MM-DD`, recommended max **90 days**)
    - `adr`: optional link to the governing ADR (required for permanent/multi-quarter exceptions)
  - CI **must fail** on any waiver whose `expires_at < today`, forcing explicit resolution (fix, re-approve with updated date, or revise the rule via ADR).
- **Governance Cadence**:
  - **PR-gate CI (fast, blocking)**: S2 dependency/cycle rules, S6 deep-import bans, Ratchet complexity caps, Waiver expiry check, optional high-confidence S1 unused-export checks.
  - **Scheduled Trend (weekly/monthly)**: re-run the native `git log` S4 scan using the exact same path exclusions and **Module** mapping as the Phase 0 baseline, and flag any upward regression in `avg_modules_per_commit` or `cross_module_coupled_pairs`.
  - **Event-driven S1–S5 re-audit**: triggered when a new top-level module lands, scheduled S4 regresses, a waiver expires unresolved, or an incident exposes hidden coupling.
- **Output**: Automated guardrail config/scripts, CI integration diff, Ratchet baseline (if brownfield), expiring waiver registry, and scheduled S4 job template.

---

## Phase 6: Re-Measure & Stop Conditions

Re-run structural diagnostics (`S1`, `S2`, `S3`, `S8`) immediately and compare a fresh native `git log` S4 scan against the Phase 0 baseline transparently (identical exclusions and module mapping, unless explicitly switching to a `<post-refactor-tag>..HEAD` window). Verify all four stop conditions:

1. **Zero new circular dependencies** and zero unwaived reverse-stability or deep-import violations (S2/S6).
2. **Top-ranked Hotspots resolved** (or explicitly accepted via documented ADR / expiring waiver).
3. **S4 Change Dispersion check** (avoid false failure from 180d pre-refactor history):
   - **Immediate post-refactor**: run the native `git log` S4 scan over `<post-refactor-tag>..HEAD` once post-refactor feature commits accumulate, **or** record Condition #3 as `PENDING (scheduled 30–90d follow-up)` — do *not* falsely fail or silently pass against a 180-day window dominated by pre-refactor and move/split commits.
   - **Scheduled follow-up**: confirm `avg_modules_per_commit` and `cross_module_coupled_pairs` improved or stabilized downward relative to the baseline.
4. **Architecture Fitness Functions active in CI** (including Ratchet baseline and Waiver expiry check) and passing on the current tree (S8).

If Condition #1, #2, or #4 is unmet (or Condition #3 regresses on follow-up), return to Phase 2 with the updated measurements rather than guessing.
