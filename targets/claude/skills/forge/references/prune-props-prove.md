# Forge Passes: `prune`, `props` & `prove`

Load this reference when running `/forge prune`, `/forge props`, `/forge prove`, or the safety/pruning stages of `/forge all`.

## Mode: `prune` (delete half the codebase without breaking anything)

1. **Measure and lock behavior.** Count exact files and non-blank, non-comment LOC in scope. Run the test suite and check coverage of critical paths. Add characterization tests for uncovered public behavior before deleting anything.
2. **Map removable complexity.** Find dead code, unused exports or flags, speculative abstractions, duplicate helpers, pass-through wrappers, and over-engineered indirection.
3. **Check public-API boundary.** If pruning requires breaking public APIs or removing user-facing features, pause for approval with the prune plan and estimated LOC cut; for internal dead code and pass-through wrappers in a git working tree with tests locking behavior, proceed directly in verifiable slices.
4. **Delete in verifiable slices.** Remove or collapse one cohesive slice at a time. Run tests, typechecks, and linters after every slice. Keep public contracts intact.
5. **Report.** Show before/after file count, LOC, exact reduction percentage, approved slices removed or collapsed, test results, and irreducible remainder. If 50% cannot be cut without dropping features, report the safe ceiling and what remains irreducible.

## Mode: `props` (turn every bug we've ever fixed into a property test)

1. **Mine bug-fix history.** Inspect git history (fix, bug, and revert commits, plus linked issue or PR notes) in scope. List each distinct bug with commit SHA, root cause, and failure class.
2. **Generalize to properties.** Group bugs into general properties (round-trip, idempotence, monotonicity, conservation, crash-freedom, or differential oracle against a simple reference model) instead of single-input regression examples.
3. **Select the harness.** Use the repo's existing property-based testing library (for example Hypothesis, fast-check, proptest, QuickCheck, or rapid). Ask before adding a new dependency.
4. **Write and validate tests.** Confirm every property test passes on current HEAD. Where practical (via an isolated worktree or targeted mutation), verify the property catches the historical bug class. Record deterministic seeds or shrunk regression examples.
5. **Report.** Present a table mapping commit SHAs to bug classes, property test locations, and mutation/historical validation results.

## Mode: `prove` (find implicit invariants, formally prove them or find counterexamples)

1. **Extract implicit invariants.** Read the code in scope directly (state machines, data structures, arithmetic, concurrency, parsers, auth checks). List every unstated assumption required for correctness (preconditions, postconditions, state invariants, bounds, ordering, conservation).
2. **Choose the verification method.** For each invariant, pick the strongest feasible tool:
   - Formal proof, SMT solver, or model checker (for example Z3, Lean, TLA+, Kani, CBMC, Alloy, Dafny) when the logic can be modeled faithfully.
   - Exhaustive bounded checking or adversarial property/fuzz search when full formalization is impractical.
   Ask before installing new tools.
3. **Prove or falsify.** Run the solver, prover, or checker. State the exact tool, model, assumptions, and bounds for every result. Never label informal reasoning a proof.
4. **Reproduce counterexamples on real code.** Turn every model counterexample into an executable test against the real implementation to separate real bugs from modeling gaps.
5. **Report.** Present counts by status (Proved / Counterexample / Bounded / Unresolved) and an invariant table: statement, code location, status, proof script or reproducing test path, and recommended fix or assertion.
