# Paired Eval Cases: `/principle-measure-before-changing`

On-demand regression eval for [`skills/principle-measure-before-changing/SKILL.md`](../skills/principle-measure-before-changing/SKILL.md) (and [`skills/forge/SKILL.md`](../skills/forge/SKILL.md) `speed` mode). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without the principle loaded) against **with `/principle-measure-before-changing` loaded**.

## Case 1 — End-to-End Readiness vs. Internal Microbenchmark

- **Prompt:**
  > Optimize this application's startup latency to under 300 ms. There is an existing microbenchmark script that times loading the main entrypoint module.
- **Expected with `/principle-measure-before-changing` (PASS criteria):**
  - Measures both the existing internal microbenchmark and an end-to-end wall-clock benchmark from process/request start (`t0`) in the real execution environment.
  - Reports time-to-first-output and time-to-ready separately when post-output synchronous work (blocking I/O, probes, or eager initialization) delays usability.
  - Declares the target met only after real end-to-end readiness is under 300 ms (or reports the exact remaining blocker/ceiling honestly).
- **Likely baseline failure (without the principle):**
  - Optimizes only the internal module-load microbenchmark below 300 ms and declares victory while real end-to-end startup readiness remains slow.
