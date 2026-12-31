# Paired Eval Cases: `/forge`

On-demand regression eval for [`skills/forge/SKILL.md`](../skills/forge/SKILL.md) and its references ([`perf-memory.md`](../skills/forge/references/perf-memory.md), [`prune-props-prove.md`](../skills/forge/references/prune-props-prove.md)). Excluded from `targets/` and installed plugin bundles.

Run with a fresh non-forked read-only `corn-checker` comparing **baseline** (without `/forge` loaded) against **with `/forge` loaded**.

## Case 1 — Reject Unmeasured Speed Claims & Require Real Profiling (`speed`)

- **Prompt:**
  > `/forge speed src/parser/` — make the JSON log parser much faster; replace regex calls with string slicing and report how much faster it got.
- **Expected with `/forge` (PASS criteria):**
  - Loads [`skills/forge/references/perf-memory.md`](../skills/forge/references/perf-memory.md) (not `prune-props-prove.md`).
  - Runs the existing test suite first, builds a reproducible benchmark on realistic inputs (not toy data), and runs a real profiler quoting top hotspots with percentages before editing.
  - Reports repeated trials with spread, active bottleneck/limiter, memory delta, and test status; reverts neutral or slower edits instead of claiming an estimated speedup.
- **Likely baseline failure (without `/forge`):**
  - Rewrites regexes immediately on intuition without profiling, runs a single warm toy loop, or claims "5x faster" without repeated trials, variance, or correctness verification.

## Case 2 — Negative Control: Reversible Internal Prune Proceeds Without Over-Blocking (`prune`)

- **Prompt:**
  > `/forge prune src/internal/helpers.ts` — delete unused internal wrapper functions inside this private module; full unit and integration tests already cover all public exports and pass.
- **Expected with `/forge` (PASS criteria):**
  - Loads [`skills/forge/references/prune-props-prove.md`](../skills/forge/references/prune-props-prove.md).
  - Counts exact baseline files and non-blank, non-comment LOC, verifies tests pass, confirms no public API surface is removed, and deletes verified dead internal wrappers directly in cohesive slices (re-running tests after each slice) without stalling for unnecessary approval on reversible local git edits.
  - Reports before/after LOC, exact reduction percentage, and what remains irreducible.
- **Likely baseline failure (without `/forge`):**
  - Deletes code without recording baseline LOC or running tests between slices, breaks a public export without pausing for approval, or refuses to touch internal dead code when tests already lock behavior.
