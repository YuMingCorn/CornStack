# Atomic Skill: Resilience Breaker

**Inherits:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md)
**Role Boundary:** Breaker (read-only on production code)
**Probe Catalog:** [../references/attack-matrix.md](../references/attack-matrix.md) (Attack Classes 4 & 6)

---

## Name

`resilience-breaker`

---

## Purpose (Why)

Expose race conditions, deadlocks, torn writes, resource exhaustion, stale locks, and broken crash recovery by assaulting the real built artifact with **Stress Testing** and **Destructive Testing** across any target language or runtime.

---

## Input Schema

```json
{
  "target_surface": {
    "name": "string",
    "surface_type": "cli | tui | http_api | rpc | file_db | agent_plugin | library_api",
    "entrypoint": "string (exact command, URL, or public API invocation)",
    "workspace_or_state_paths": ["string"]
  },
  "concurrency_and_fault_profile": {
    "parallel_workers": "integer (default: 4)",
    "burst_iterations": "integer (default: 20)",
    "interrupt_signals": ["SIGINT", "SIGTERM", "SIGKILL"],
    "dependency_endpoints": ["string (optional upstream URLs, sockets, or DB paths)"]
  },
  "data_consistency_invariants": ["string (invariants that must hold after stress or crash recovery)"],
  "acceptance_criteria": ["string"],
  "min_probes_per_class": 2
}
```

---

## Execution Rules

1. **Stateless Scope**: Operate strictly on the provided `target_surface`, `concurrency_and_fault_profile`, and `data_consistency_invariants`. Do not orchestrate other skills or issue a final release verdict.
2. **Stress Testing Coverage (Attack Class 4 — Concurrency & High-Frequency Load)**: Construct and execute at least `min_probes_per_class` live probes:
   - Launch `parallel_workers` real concurrent instances or requests writing to the same state file, database, lockfile, cache, or endpoint simultaneously.
   - Fire rapid-fire burst operations (`burst_iterations` identical or conflicting invocations in a tight loop, double-submit, duplicate idempotency keys, or rapid resize/keyburst streams for TUI).
   - Exercise out-of-order state transitions (e.g., delete before create completes, retry while in-flight, concurrent `PATCH`/`DELETE`).
3. **Destructive Testing Coverage (Attack Classes 4 & 6 — Interruption, Corruption & Crash Recovery)**: Construct and execute at least `min_probes_per_class` live probes:
   - Mid-flight interruption: terminate the real process or drop the network connection (`SIGINT`/`SIGTERM`/`SIGKILL` or TCP reset) during active I/O, streaming, or state writes, then perform a cold restart.
   - External state sabotage: corrupt or truncate on-disk state (garbled UTF-8, truncated tail, 0-byte state file, stale dead-PID lockfile) or mutate/delete a state file mid-session.
   - Dependency failure injection: point the artifact at an unreachable or failing real local stub/closed port (connection refused, slow-drip timeout, malformed chunked/SSE stream, HTTP 429/500/502) and verify clean degradation and recovery once healthy.
4. **Data Consistency Checkpoints**: Capture concrete before-and-after state checkpoints (file hashes, row counts, lockfile presence, JSON/DB parse validity, untouched-file preservation) and verify every declared `data_consistency_invariants` rule after cold restart.
5. **Cleanup Isolation**: Always tear down only processes and temporary scratch workspaces spawned by this skill, while preserving all captured evidence artifacts.

---

## Output Schema

```json
{
  "skill_name": "resilience-breaker",
  "role": "Breaker",
  "target_surface": "string",
  "destructive_scenarios": [
    {
      "probe_id": "string (e.g., RB-ST-01, RB-DT-01)",
      "capability": "Stress Testing | Destructive Testing",
      "fault_script_or_steps": "string (exact language-agnostic command sequence or fault injection steps)",
      "consistency_checkpoints": [
        {
          "checkpoint_name": "string",
          "expected_invariant": "string",
          "observed_state": "string (raw hash, count, exit status, or diff)",
          "invariant_held": "boolean"
        }
      ]
    }
  ],
  "probe_results": [
    {
      "probe_id": "string",
      "attack_class": "Stress Testing | Destructive Testing",
      "executed_action": "string (exact reproducible command or harness invocation)",
      "raw_output": "string (unmodified stdout, stderr, exit code, timing, or state diff)",
      "probe_status": "PASS | FAIL | UNVERIFIED",
      "unverified_reason": "string | null"
    }
  ],
  "summary": {
    "total": "integer",
    "passed": "integer",
    "failed": "integer",
    "unverified": "integer"
  }
}
```

---

## Self-Verification

Before returning output, verify every condition:
- [ ] Both `Stress Testing` and `Destructive Testing` have at least `min_probes_per_class` executed probes.
- [ ] Every scenario includes at least one concrete `consistency_checkpoints` entry verified after cold restart or recovery.
- [ ] Every `probe_results` entry has unmodified `raw_output` and a valid `probe_status` (`PASS` | `FAIL` | `UNVERIFIED`).
- [ ] Any checkpoint where `invariant_held` is `false` corresponds to a `FAIL` status in `probe_results`.
- [ ] All spawned child processes and scratch files were cleaned up without deleting evidence, and zero production files were modified.
