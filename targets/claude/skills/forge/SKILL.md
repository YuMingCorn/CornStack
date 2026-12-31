---
name: forge
description: "Baseline-measured codebase engineering in five modes: speed, memory, prune (halve code safely), props (bug fixes to property tests), prove (verify invariants or find counterexamples), or all in sequence."
argument-hint: "[optional optimization goal or path]"
disable-model-invocation: true
---

# Forge

Run high-leverage, measurement-backed engineering passes on a codebase or module. Describe the goal in plain language or pass a mode (`speed`, `memory`, `prune`, `props`, `prove`, or `all`). If neither a goal nor a mode is given, ask which pass to run before touching any file. Reply in the user's language.

## Shared rules

1. **Measure before changing anything.** Capture the exact baseline (benchmark numbers, memory profile, LOC counts, bug-fix commits, or target scope) and verify the existing test suite first.
2. **Autonomy boundary.** Proceed directly on reversible local edits in a git working tree once tests lock behavior; pause for explicit approval before public API removals, irreversible deletions outside git, or installing new external tools or dependencies.
3. **Explain the number (never fake a target).** Never weaken tests, drop edge cases, game benchmarks, or claim a proof from informal reading. For every reported speedup or memory reduction, name the active bottleneck/limiter, run repeated trials with variance/spread, verify zero error-rate regression under load, and rule out measurement artifacts (dead-code elimination, warm-cache skew, or skipped work). Report exact measured ceilings/floors honestly.

## Mode router

Load only the reference file needed for the active pass:

| Mode | Goal | Reference |
|---|---|---|
| `speed` | Profile and attack order-of-magnitude latency/throughput bottlenecks | [`references/perf-memory.md`](references/perf-memory.md) |
| `memory` | Profile and cut peak RSS, heap, and allocations without hiding slowdowns | [`references/perf-memory.md`](references/perf-memory.md) |
| `prune` | Remove dead code, wrappers, and speculative complexity without breaking contracts | [`references/prune-props-prove.md`](references/prune-props-prove.md) |
| `props` | Mine bug-fix history and generalize bug classes into property tests | [`references/prune-props-prove.md`](references/prune-props-prove.md) |
| `prove` | Extract implicit invariants and run formal/bounded checks or counterexample repros | [`references/prune-props-prove.md`](references/prune-props-prove.md) |
| `all` | Run all five passes in safety-first order (below) | Load each reference as its stage begins |

## Mode: `all` (safety-first sequence)

Run the five passes in the order that builds safety and clean data layout before aggressive speed edits:

1. **`props`**: mine historical bugs into property tests to strengthen the safety net first.
2. **`prove`**: extract implicit invariants, run formal/bounded checks, and turn counterexamples into reproducing tests before restructuring.
3. **`prune`**: delete dead code and over-engineered complexity with the strengthened suite guarding behavior (pausing only if public APIs or user-facing features would change).
4. **`memory`**: profile and shrink memory footprint via streaming, compact layouts, and zero-copy structures on the simplified, verified codebase.
5. **`speed`**: benchmark, profile, and optimize latency and throughput on the compact layout without silently undoing memory gains (surface any space-time trade-off explicitly).

Keep every approval gate and verification check intact between passes. Re-run the full test suite and property tests after `prune`, `memory`, and `speed`. Lead with the combined scorecard, then per-pass tables from the active references.

## Do not

- Do not optimize speed or memory without a reproducible baseline benchmark, repeated runs with spread, limiter identification, and profiler data.
- Do not claim memory wins that silently trade RAM for unbounded temp/disk bloat or severe latency regressions without stating the trade-off.
- Do not delete code before locking behavior with tests (or remove public APIs without approval).
- Do not write single-input unit tests and label them property tests.
- Do not call informal reading a formal proof; separate proved, bounded-checked, and unverified claims.
- Do not weaken tests, skip edge cases, or hide unmet targets.
