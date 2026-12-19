# Playbook: Zero-Trust E2E Gate

**Constitution:** [constitution.md](constitution.md)
**Probe Catalog:** [attack-matrix.md](attack-matrix.md)

Stateful release gate driving the real built artifact through its native toolchain and public boundaries.

## State Machine

```text
[S0: INIT] -> [S1: E2E_BASELINE] -> [S2: ADVERSARIAL_WAVE]
                 │ (FAIL/UNVERIFIED)   │ (FAIL/UNVERIFIED)
                 └──▶ [B1: FORENSICS] ◀┘
                                       │
   ├──(failed > 0 OR unverified > 0)───┴─────────────────────▶ [S4: FINAL_GATE]
   └──(failed == 0 AND unverified == 0) -> [S3: HELL_MODE_R2] -> [S4: FINAL_GATE]
                                               │ (any anomaly -> [B1: FORENSICS])
[S4: FINAL_GATE] -> APPROVED (DONE) | REJECTED -> (optional) [S5: REGRESSION_DEFENSE_LOOP] -> Fresh Breaker -> [S1]
```

## Input

`target_surface` (`name`, `surface_type`: `cli | tui | http_api | rpc | file_db | agent_plugin | library_api`, `entrypoint`, `workspace_or_state_paths`), `acceptance_criteria`, `input_contract`, `concurrency_and_fault_profile`, `data_consistency_invariants`, `trust_boundaries`, `fail_fast` (default `false`), `enable_defense_loop` (default `false`).

## Execution Sequence

1. **S0 `INIT`:** Load [constitution.md](constitution.md) for this run and every subagent. Lock observable `acceptance_criteria` (derive from public spec/CLI help/API contract if omitted). Build and start the real artifact; if build/startup fails, record `FAIL` and route to `B1`.
2. **S1 `E2E_BASELINE`:** Run Attack Class 1 in [attack-matrix.md](attack-matrix.md): cold start -> full workflow -> real persistence -> clean exit -> cold restart -> verify state survives; run twice for idempotency. Happy-path pass never suffices—always proceed to `S2`. Route any `FAIL` or `UNVERIFIED` to `B1`.
3. **S2 `ADVERSARIAL_WAVE`:** Dispatch fresh read-only Breaker subagent(s) (zero shared implementation context) to run in order:
   1. [probes/input-adversary.md](probes/input-adversary.md)
   2. [probes/resilience-breaker.md](probes/resilience-breaker.md)
   3. [probes/boundary-defender.md](probes/boundary-defender.md)
4. **B1 `FORENSICS_BRANCH` (on any `FAIL`, `UNVERIFIED`, or anomaly in `S1`/`S2`/`S3`):** Force-invoke [probes/defect-forensics.md](probes/defect-forensics.md) and append `defect_reports`. If `fail_fast` is `false` and target is reachable, finish the current wave to surface all MREs in one pass; if `true`, jump straight to `S4` (`REJECTED`).
5. **S3 `HELL_MODE_ROUND_2` (0-bug penalty, only when `S1`+`S2` have 0 `FAIL` and 0 `UNVERIFIED`):** Pick the 3 highest-risk boundaries and run 3 chained multi-fault probes (at least 2 simultaneous hostile conditions each, per [attack-matrix.md](attack-matrix.md)). Route any failure to `B1`.
6. **S4 `FINAL_GATE` (`Strict Pass/Fail`, `Unverified = Fail`):**
   - `APPROVED`: `failed == 0`, `unverified == 0`, every acceptance criterion proven live, all 3 Breaker skills met minimum probes, and `S3` passed 3 chained probes.
   - `REJECTED`: any `FAIL`, any `UNVERIFIED`, or any unproven criterion / skipped attack class. List all unexecuted checks under `unverified_risk_zone` as `UNVERIFIED (FAIL)`.
7. **S5 `REGRESSION_DEFENSE_LOOP` (only when `enable_defense_loop` is `true` and `S4` is `REJECTED`, max 2 rounds):**
   - Dispatch **Builder** running [probes/defense-remediation.md](probes/defense-remediation.md); require `approval_status: "PENDING_FRESH_BREAKER"` with red-before-fix and green-after-fix zero-mock evidence.
   - Dispatch a **fresh Breaker** to re-run every failed MRE, `S1`, and `S3` on `touched_boundaries`.
   - Cap `S5` at **2 rounds** (prevent infinite loops). If round 2 still returns `REJECTED`, halt, keep verdict `REJECTED`, and report remaining `defect_reports` and `unverified_risk_zone` as known blockers.

## Output Schema

```json
{
  "playbook": "zero-trust-e2e-gate",
  "target_surface": "string",
  "gate_verdict": "APPROVED | REJECTED",
  "acceptance_criteria_results": [{"criterion": "string", "status": "PASS | FAIL | UNVERIFIED", "supporting_probe_ids": ["string"]}],
  "totals": {"probes_executed": 0, "passed": 0, "failed": 0, "unverified": 0, "hell_mode_executed": false},
  "defect_reports": [],
  "unverified_risk_zone": [{"probe_id": "string", "reason": "string", "gate_effect": "UNVERIFIED = FAIL"}]
}
```
