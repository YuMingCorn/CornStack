# Playbook: Zero-Trust E2E Gate

**Constitution:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md)
**Probe Catalog:** [../references/attack-matrix.md](../references/attack-matrix.md)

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

1. **S0 `INIT`:** Load [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md) for this run and every subagent. Lock observable `acceptance_criteria` (derive from public spec/CLI help/API contract if omitted). Build and start the real artifact; if build/startup fails, record `FAIL` and route to `B1`.
2. **S1 `E2E_BASELINE`:** Run Attack Class 1 in [../references/attack-matrix.md](../references/attack-matrix.md): cold start -> full workflow -> real persistence -> clean exit -> cold restart -> verify state survives; run twice for idempotency. Happy-path pass never suffices—always proceed to `S2`. Route any `FAIL` or `UNVERIFIED` to `B1`.
3. **S2 `ADVERSARIAL_WAVE`:** Dispatch fresh read-only Breaker subagent(s) (zero shared implementation context) to run in order:
   1. [../skills/input-adversary.md](../skills/input-adversary.md)
   2. [../skills/resilience-breaker.md](../skills/resilience-breaker.md)
   3. [../skills/boundary-defender.md](../skills/boundary-defender.md)
4. **B1 `FORENSICS_BRANCH` (on any `FAIL`, `UNVERIFIED`, or anomaly in `S1`/`S2`/`S3`):** Force-invoke [../skills/defect-forensics.md](../skills/defect-forensics.md) and append `defect_reports`. If `fail_fast` is `false` and target is reachable, finish the current wave to surface all MREs in one pass; if `true`, jump straight to `S4` (`REJECTED`).
5. **S3 `HELL_MODE_ROUND_2` (0-bug penalty, only when `S1`+`S2` have 0 `FAIL` and 0 `UNVERIFIED`):** Pick the 3 highest-risk boundaries and run 3 chained multi-fault probes (at least 2 simultaneous hostile conditions each, per [../references/attack-matrix.md](../references/attack-matrix.md)). Route any failure to `B1`.
6. **S4 `FINAL_GATE` (`Strict Pass/Fail`, `Unverified = Fail`):**
   - `APPROVED`: `failed == 0`, `unverified == 0`, every acceptance criterion proven live, all 3 Breaker skills met minimum probes, and `S3` passed 3 chained probes.
   - `REJECTED`: any `FAIL`, any `UNVERIFIED`, or any unproven criterion / skipped attack class. List all unexecuted checks under `unverified_risk_zone` as `UNVERIFIED (FAIL)`.
7. **S5 `REGRESSION_DEFENSE_LOOP` (only when `enable_defense_loop` is `true` and `S4` is `REJECTED`):**
   - Dispatch **Builder** running [../skills/defense-remediation.md](../skills/defense-remediation.md); require `approval_status: "PENDING_FRESH_BREAKER"` with red-before-fix and green-after-fix zero-mock evidence.
   - Dispatch a **fresh Breaker** to re-run every failed MRE, `S1`, and `S3` on `touched_boundaries` until `S4` returns `APPROVED`.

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
