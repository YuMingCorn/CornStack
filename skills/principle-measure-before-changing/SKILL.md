---
name: principle-measure-before-changing
description: "Capture a reproducible baseline and end-to-end readiness wall-clock before optimizing; change one variable at a time and keep only verified wins. Use only when the user types /principle-measure-before-changing."
disable-model-invocation: true
---

# Measure Before Changing

Never optimize speed, memory, or code size on intuition. Capture a reproducible baseline metric on a locked workload before editing, change one variable at a time, and keep only changes that beat the baseline cleanly.

- **End-to-end latency:** Measure real wall-clock readiness from process or request start (`t0`) in the target environment—never accept an internal microbenchmark alone, and separate first-output from time-to-ready.
- **Controlled loop:** Record raw baseline numbers (warmup, sample size, environment), profile the hot path, apply one focused change, and re-measure with the identical method.
- **Revert ruthlessly:** Discard any change whose gain falls within noise, shifts cost elsewhere, or breaks behavior.
- **Red flags:** Caching or parallelizing before measuring, comparing cold vs. warm runs, or keeping complex code "because it looks faster."
