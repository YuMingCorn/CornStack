---
name: principle-measure-before-changing
description: "Core optimization principle: establish a repeatable baseline metric before editing code, change one variable at a time, and keep only verified wins. Use only when the user types /principle-measure-before-changing."
disable-model-invocation: true
---

# Measure Before Changing

## The Principle

Never optimize speed, memory, bundle size, or resource usage on intuition. Capture a reproducible baseline measurement first, change one variable at a time, and keep only changes that beat the baseline cleanly.

## Why It Matters

Guesses about hot paths are routinely wrong. Speculative optimizations add complexity, subtle concurrency or caching bugs, and hidden regressions while leaving the real bottleneck untouched.

## How to Apply

1. Define the target metric (p95 latency, peak RSS, allocations, throughput, size) and lock a repeatable workload before editing.
2. For user-perceived latency (startup, response, or readiness), measure end-to-end wall-clock from process or request start (`t0`) in the real execution environment; do not accept an internal initialization or helper microbenchmark alone. Separate time-to-first-output from time-to-ready when post-output synchronous work can still delay usability.
3. Measure and record the baseline first with raw numbers, warmup behavior, sample size, and environment notes.
4. Profile or inspect the measured hot path, make one focused change, and re-measure on the identical workload.
5. Revert immediately if the gain is within noise or breaks behavior; keep only measured, verified improvements.

## Red Flags

- Rewriting loops, adding caches, or introducing threads before capturing a single baseline number.
- Comparing timings across different inputs, cold vs. warm runs, or changed workloads.
- Keeping complex code "because it looks faster" when benchmarks are flat or noisy.
- Optimizing rare setup paths instead of the dominant measured bottleneck.
- Claiming a latency target is met from an internal microbenchmark while real end-to-end readiness remains blocked.
