# Boundary Design, Safe Refactoring & Guardrails (S6–S8)

Use S6 during **Phase 3 (Design)** while still read-only. Execute S7 (**Phase 4**) and S8 (**Phase 5**) only after the user explicitly approves the migration plan.

---

## S6: Boundary Design (Read-Only Proposal)

- **Answers**: How should the system's modules be cut and encapsulated?
- **Vocabulary**: High Cohesion, Low Coupling, Layer Slicing (by tech), Feature Slicing (by domain/capability), Colocation, Boundary & Encapsulation, Over-engineering.
- **Inputs**: Completed S1–S5 diagnostic reports and Phase 2 Hotspot ranking.
- **Design Rules**:
  - **Common Closure Principle**: things that change together (proven by S4 co-change data) belong in the same module.
  - **Default to Feature Slicing**: slice by domain/capability by default; use pure technical layers only for small repos or genuinely cross-cutting infrastructure.
  - **Colocation**: keep helpers used in one place next to their caller; promote to shared modules only when multiple independent callers genuinely share the concept.
  - **Minimal Public Surface**: each module exposes a small public contract; external callers must not reach into internals.
  - **No Zero-Value Layers**: every layer must justify its existence; pass-through wrappers that only forward calls should be deleted via dead-code pruning.
  - **Respect Stability Direction**: dependencies in the target design must obey S2 (`unstable -> stable`, zero cycles).
- **Output**: Target structure (optionally rendered as an architecture diagram), `Current -> Target` mapping table, and a phased migration plan ordered by Hotspot ROI. **Pause here for explicit user approval.**

---

## S7: Safe Refactoring (Execution Layer)

- **Answers**: How do we reach the approved target structure without breaking observable behavior?
- **Rules**:
  - **Safety Net first**: before editing production code, verify critical behaviors have executable tests or comparable golden outputs. Run a static test-suite audit on existing tests to eliminate mocked-SUT false confidence; if no Safety Net exists, build characterization tests first.
  - **One change kind per batch**: separate **move**, **rename**, **split**, and **delete** into distinct, independently verifiable, revertible steps.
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

- **Answers**: How do we prevent architectural drift after refactoring?
- **Vocabulary**: Architecture Fitness Function.
- **Rules**:
  - Encode S6 boundaries and S2 dependency directions as automated checks (e.g., `import-linter`, `dependency-cruiser`, `archunit`, `go vet` / custom AST/lint check).
  - Fail CI on circular dependencies, forbidden cross-boundary imports, and agreed complexity caps.
  - Every rule must include a one-line explanation of *why* it exists.
  - Any intentional exception must be registered explicitly with an owner and reason (never silent global disables).
- **Output**: Automated guardrail config/scripts, CI integration diff, and explicit exception registry.

---

## Phase 6: Re-Measure & Stop Conditions

Re-run Phase 1 diagnostics using the **exact same method** (`scripts/git_hotspots.py --compare <baseline.json>` plus S1/S2/S3 checks) and verify all four stop conditions:

1. **Zero circular dependencies** and zero unwaived reverse-stability violations (S2).
2. **Top-ranked Hotspots resolved** (or explicitly accepted with documented rationale).
3. **Change dispersion improved** (or stabilized downward) compared against Phase 0 baseline (S4).
4. **Architecture Fitness Functions active in CI** and passing on the current tree (S8).

If any stop condition is unmet, return to Phase 2 with the updated measurements rather than guessing.
