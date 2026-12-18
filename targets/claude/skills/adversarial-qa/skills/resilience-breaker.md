# Atomic Skill: `resilience-breaker`

**Inherits:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md) | **Role:** Breaker (read-only) | **Catalog:** [../references/attack-matrix.md](../references/attack-matrix.md) (Classes 4 & 6)

## Input

`target_surface`, `concurrency_and_fault_profile` (`parallel_workers` default `4`, `burst_iterations` default `20`, `interrupt_signals`, `dependency_endpoints`), `data_consistency_invariants`, `acceptance_criteria`, `min_probes_per_class` (default `2`).

## Rules

1. **Stateless scope:** Test only `target_surface` against `concurrency_and_fault_profile` and `data_consistency_invariants`. Do not orchestrate other skills or issue a release verdict.
2. **Stress Testing (Class 4, >= `min_probes_per_class` live probes):**
   - Launch `parallel_workers` real concurrent writers against the same state file, DB, lockfile, cache, or endpoint.
   - Fire `burst_iterations` rapid-fire identical/conflicting calls (double-submit, duplicate idempotency keys, TUI resize/keybursts) and out-of-order transitions (delete before create, concurrent `PATCH`/`DELETE`).
3. **Destructive Testing (Classes 4 & 6, >= `min_probes_per_class` live probes):**
   - Mid-flight interruption: `SIGINT`/`SIGTERM`/`SIGKILL` or TCP reset during active I/O or writes, followed by cold restart.
   - State sabotage: garbled UTF-8, truncated tail, 0-byte state file, stale dead-PID lockfile, or mid-session file mutation/deletion.
   - Dependency faults: closed port, slow-drip timeout, malformed chunked/SSE stream, HTTP 429/500/502; verify clean degradation and recovery.
4. **Consistency checkpoints:** Capture before/after hashes, row counts, lockfile presence, and parse validity after cold restart; any broken invariant is `FAIL`.
5. **Cleanup:** Tear down only spawned processes and scratch dirs while preserving captured evidence.

## Output

Return JSON with `skill_name: "resilience-breaker"`, `role: "Breaker"`, `target_surface`, `destructive_scenarios` (`probe_id`, `capability`: `Stress Testing | Destructive Testing`, `fault_script_or_steps`, `consistency_checkpoints`: `checkpoint_name`, `expected_invariant`, `observed_state`, `invariant_held`), `probe_results` (per Constitution), and `summary`.

## Check Before Returning

- Both classes met `min_probes_per_class`, every scenario verified >= 1 post-recovery checkpoint, every `invariant_held: false` is `FAIL`, spawned processes cleaned up, and zero production files changed.
