---
name: forge
description: "Runs high-leverage codebase engineering in five modes: speed (100x faster), memory (100x less memory), prune (cut half the code without breaking behavior), props (turn past bug fixes into property tests), prove (find implicit invariants and prove them or find counterexamples), or all (run all five in sequence). Use only when the user types /forge."
argument-hint: "[optional optimization goal or path]"
disable-model-invocation: true
---

# Forge

Run one of five high-leverage engineering passes on a codebase or module, grounded in measurements, tests, or formal checks.

Describe the goal in plain language (or pass an optional mode such as `speed`, `memory`, `prune`, `props`, `prove`, or `all`). If neither a goal nor a mode is given, ask which pass to run before touching any file. Talk to the user in the language they use.

## Shared rules

1. **Measure before changing anything.** Capture the exact baseline (benchmark numbers, memory profile, line counts, bug-fix commits, or target scope) and verify the existing test suite first.
2. **Autonomy boundary.** Proceed directly on reversible local edits in a git working tree once tests lock behavior; pause for explicit approval before public API removals, irreversible deletions outside git, or installing new external tools or dependencies.
3. **Explain the number (never fake a target).** Do not weaken tests, drop edge cases, game benchmarks, or claim a proof from informal reading. For every reported speedup or memory reduction, name the active bottleneck/limiter, run repeated trials with variance/spread, verify zero error-rate regression under load, and rule out measurement artifacts (dead-code elimination, warm-cache skew, or skipped work). If a target hits a hard limit, report the exact measured number and the reason.

## Mode: `speed` (make this 100x faster)

1. **Lock correctness and build a real benchmark.** Run the existing tests and define a reproducible benchmark on realistic inputs (not toy data). Record p50, p95, p99, throughput, and memory. For user-perceived startup or readiness targets, pair any internal microbenchmark with end-to-end wall-clock measurement from process/request start (`t0`), reporting first output and full readiness separately when post-output synchronous work exists.
2. **Profile before editing.** Run a real profiler (CPU, wall time, allocations, I/O, or query plan) and quote the top hotspots with exact percentages.
3. **Attack order-of-magnitude bottlenecks first.** Prioritize algorithmic complexity, data layout, batching, vectorization, eliminating redundant I/O or serialization, precomputation, and concurrency over micro-tweaks.
4. **Iterate with evidence.** After each change, rerun correctness checks and the exact same benchmark. Keep only measured wins; revert neutral or slower edits.
5. **Report.** Present a baseline-versus-final table (latency, throughput, speedup factor, memory delta, test status). If hardware or I/O caps the gain below 100x, state the measured ceiling and what structural change would be needed next.

## Mode: `memory` (use 100x less memory)

1. **Lock correctness and build a real memory benchmark.** Run the existing tests and define a reproducible workload on realistic data sizes (not toy inputs). Record peak RSS, peak heap or live working set, total allocations, GC pause or fragmentation metrics when applicable, and wall-clock latency so memory gains do not hide severe slowdowns.
2. **Profile memory before editing.** Run a real memory profiler (for example heap snapshots, allocation flamegraphs, `tracemalloc`, `pprof`, `heaptrack`, `DHAT`, `massif`, or a runtime-native profiler) and quote the top retaining objects, allocation sites, and byte shares with exact percentages.
3. **Attack order-of-magnitude memory bottlenecks first.** Prioritize structural wins over minor tweaks: streaming or chunked/out-of-core processing instead of loading full datasets, zero-copy views/slices or `mmap`, compact data layouts (struct-of-arrays, packed/unboxed typed arrays, bitsets, string interning, delta/dictionary encoding), arena or buffer reuse, bounded caches with backpressure, and fixing retained references or leaks.
4. **Iterate with evidence.** After each change, rerun correctness checks and the exact same memory and latency benchmark. Keep only measured reductions; revert neutral edits or changes that regress latency beyond an acceptable trade-off without approval.
5. **Report.** Present a baseline-versus-final table (peak RSS, peak heap, total allocations, reduction factor, latency/throughput delta, test status). If the irreducible working set or protocol caps reduction below 100x, state the measured floor and what architectural change would be needed next.

## Mode: `prune` (delete half the codebase without breaking anything)

1. **Measure and lock behavior.** Count exact files and non-blank, non-comment LOC in scope. Run the test suite and check coverage of critical paths. Add characterization tests for uncovered public behavior before deleting anything.
2. **Map removable complexity.** Find dead code, unused exports or flags, speculative abstractions, duplicate helpers, pass-through wrappers, and over-engineered indirection.
3. **Check public-API boundary.** If pruning requires breaking public APIs or removing user-facing features, pause for approval with the prune plan and estimated LOC cut; for internal dead code and pass-through wrappers in a git working tree with tests locking behavior, proceed directly in verifiable slices.
4. **Delete in verifiable slices.** Remove or collapse one cohesive slice at a time. Run tests, typechecks, and linters after every slice. Keep public contracts intact.
5. **Report.** Show before/after file count, LOC, exact reduction percentage, what was removed or collapsed, and verification results. If 50% cannot be cut without dropping features, report the safe ceiling and what remains irreducible.

## Mode: `props` (turn every bug we've ever fixed into a property test)

1. **Mine bug-fix history.** Inspect git history (fix, bug, and revert commits, plus linked issue or PR notes) in scope. List each distinct bug with commit SHA, root cause, and failure class.
2. **Generalize to properties.** Group bugs into general properties (round-trip, idempotence, monotonicity, conservation, crash-freedom, or differential oracle against a simple reference model) instead of single-input regression examples.
3. **Select the harness.** Use the repo's existing property-based testing library (for example Hypothesis, fast-check, proptest, QuickCheck, or rapid). Ask before adding a new dependency.
4. **Write and validate tests.** Confirm every property test passes on current HEAD. Where practical (via an isolated worktree or targeted mutation), verify the property catches the historical bug class. Record deterministic seeds or shrunk regression examples.
5. **Report.** Present a table mapping commit SHAs to bug classes, property test locations, and validation results (passes on HEAD, catches historical bug or mutation).

## Mode: `prove` (find implicit invariants, formally prove them or find counterexamples)

1. **Extract implicit invariants.** Read the code in scope directly (state machines, data structures, arithmetic, concurrency, parsers, auth checks). List every unstated assumption required for correctness (preconditions, postconditions, state invariants, bounds, ordering, conservation).
2. **Choose the verification method.** For each invariant, pick the strongest feasible tool:
   - Formal proof, SMT solver, or model checker (for example Z3, Lean, TLA+, Kani, CBMC, Alloy, Dafny) when the logic can be modeled faithfully.
   - Exhaustive bounded checking or adversarial property/fuzz search when full formalization is impractical.
   Ask before installing new tools.
3. **Prove or falsify.** Run the solver, prover, or checker. State the exact tool, model, assumptions, and bounds for every result. Never label informal reasoning a proof.
4. **Reproduce counterexamples on real code.** Turn every model counterexample into an executable test against the real implementation to separate real bugs from modeling gaps.
5. **Report.** Present an invariant table: statement, code location, status (Proved, Counterexample found, Bounded-checked, or Unresolved), proof script or reproducing test path, and recommended fix or assertion.

## Mode: `all` (run all five passes in order)

Run the five passes in the order that builds safety and clean data layout before making aggressive speed changes:

1. **`props`**: mine historical bugs into property tests to strengthen the safety net first.
2. **`prove`**: extract implicit invariants, run formal/bounded checks, and turn any real counterexamples into reproducing tests before restructuring.
3. **`prune`**: delete dead code and over-engineered complexity with the strengthened test suite guarding behavior (pausing only if public APIs or user-facing features would change).
4. **`memory`**: profile and shrink memory footprint via streaming, compact layouts, and zero-copy structures on the simplified, verified codebase.
5. **`speed`**: benchmark, profile, and optimize latency and throughput on the compact layout without silently undoing the memory gains (surface any space-time trade-off explicitly).

Keep every approval gate and verification check intact between passes. Re-run the full test suite and property tests after `prune`, `memory`, and `speed`.

## Message format

Lead with the key numbers first, then use short sections:

- **`speed`**: speedup factor, benchmark table, profiler hotspots, kept changes, and remaining ceiling.
- **`memory`**: memory reduction factor, before/after memory and latency table, top profiler retention and allocation hotspots, kept changes, and remaining floor.
- **`prune`**: before/after LOC and percentage cut, approved slices removed, test results, and irreducible remainder.
- **`props`**: commits mined, bug classes covered, property test table, and mutation/historical validation results.
- **`prove`**: invariants found, counts by status (Proved / Counterexample / Bounded / Unresolved), invariant table, and reproducing tests or proof artifacts.
- **`all`**: combined scorecard covering all five passes in order, followed by the per-pass details.

## Do not

- Do not optimize speed or memory without a reproducible baseline benchmark, repeated runs with spread, limiter identification, and profiler data.
- Do not claim memory wins that silently trade RAM for unbounded temp/disk bloat or severe latency regressions without stating the trade-off.
- Do not delete code before locking behavior with tests (or remove public APIs without approval).
- Do not write single-input unit tests and label them property tests.
- Do not call informal reading a formal proof; separate proved, bounded-checked, and unverified claims.
- Do not weaken tests, skip edge cases, or hide unmet targets.
