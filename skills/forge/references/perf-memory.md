# Forge Passes: `speed` & `memory`

Load this reference when running `/forge speed`, `/forge memory`, or the performance/memory stages of `/forge all`.

## Mode: `speed` (make this 100x faster)

1. **Lock correctness and build a real benchmark.** Run the existing tests and define a reproducible benchmark on realistic inputs (not toy data). Record p50, p95, p99, throughput, and memory. For user-perceived startup or readiness targets, pair any internal microbenchmark with end-to-end wall-clock measurement from process/request start (`t0`), reporting first output and full readiness separately when post-output synchronous work exists.
2. **Profile before editing.** Run a real profiler (CPU, wall time, allocations, I/O, or query plan) and quote the top hotspots with exact percentages.
3. **Attack order-of-magnitude bottlenecks first.** Prioritize algorithmic complexity, data layout, batching, vectorization, eliminating redundant I/O or serialization, precomputation, and concurrency over micro-tweaks.
4. **Iterate with evidence.** After each change, rerun correctness checks and the exact same benchmark. Keep only measured wins; revert neutral or slower edits.
5. **Report.** Present a baseline-versus-final table (latency, throughput, speedup factor, memory delta, test status), profiler hotspots, kept changes, and remaining ceiling. If hardware or I/O caps the gain below 100x, state the measured ceiling and what structural change would be needed next.

## Mode: `memory` (use 100x less memory)

1. **Lock correctness and build a real memory benchmark.** Run the existing tests and define a reproducible workload on realistic data sizes (not toy inputs). Record peak RSS, peak heap or live working set, total allocations, GC pause or fragmentation metrics when applicable, and wall-clock latency so memory gains do not hide severe slowdowns.
2. **Profile memory before editing.** Run a real memory profiler (for example heap snapshots, allocation flamegraphs, `tracemalloc`, `pprof`, `heaptrack`, `DHAT`, `massif`, or a runtime-native profiler) and quote the top retaining objects, allocation sites, and byte shares with exact percentages.
3. **Attack order-of-magnitude memory bottlenecks first.** Prioritize structural wins over minor tweaks: streaming or chunked/out-of-core processing instead of loading full datasets, zero-copy views/slices or `mmap`, compact data layouts (struct-of-arrays, packed/unboxed typed arrays, bitsets, string interning, delta/dictionary encoding), arena or buffer reuse, bounded caches with backpressure, and fixing retained references or leaks.
4. **Iterate with evidence.** After each change, rerun correctness checks and the exact same memory and latency benchmark. Keep only measured reductions; revert neutral edits or changes that regress latency beyond an acceptable trade-off without approval.
5. **Report.** Present a baseline-versus-final table (peak RSS, peak heap, total allocations, reduction factor, latency/throughput delta, test status), top retention/allocation hotspots, kept changes, and remaining floor. If the irreducible working set or protocol caps reduction below 100x, state the measured floor and what architectural change would be needed next.
