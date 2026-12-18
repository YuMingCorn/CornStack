# Playbook: Zero-Trust E2E Gate

**Mode:** **Adversarial Testing** & **Red Teaming** Release Orchestrator
**Constitution:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md)
**Probe Catalog:** [../references/attack-matrix.md](../references/attack-matrix.md)

This playbook is the stateful orchestrator (State Machine) of the `adversarial-qa` system. It governs execution order, Atomic Skill dispatch, failure branching, Hell-Mode escalation, final release gating, and optional remediation loops. It is strictly language-agnostic and drives the real built artifact using the target repository's native toolchain and public boundaries.

---

## State Machine Overview

```text
[S0: INIT]
   │  Load Guardrails + Acceptance Criteria + Target Surface
   ▼
[S1: E2E_BASELINE] ────(any FAIL/UNVERIFIED)───▶ [B1: FORENSICS_BRANCH]
   │  Full E2E + Persistence + Idempotency (Happy Path-only FORBIDDEN)
   ▼
[S2: ADVERSARIAL_WAVE] ─(any FAIL/UNVERIFIED)──▶ [B1: FORENSICS_BRANCH]
   │  1. input-adversary  2. resilience-breaker  3. boundary-defender
   ▼
   ├──(failed > 0 OR unverified > 0)──────────────────────────────┐
   │                                                              ▼
   └──(failed == 0 AND unverified == 0)──▶ [S3: HELL_MODE_ROUND_2]│
                                              │  (any anomaly)    │
                                              ├──▶ [B1: FORENSICS]│
                                              ▼                   ▼
                                         [S4: FINAL_GATE (Strict Pass/Fail)]
                                              ├── APPROVED (Strict Pass) ──▶ DONE
                                              └── REJECTED (Strict Fail)
                                                     │
                                                     ▼ (only if fix-loop requested)
                                         [S5: REGRESSION_DEFENSE_LOOP]
                                              │  Builder: defense-remediation
                                              └──▶ Fresh Breaker ──▶ [S1 / Re-verify]
```

---

## Orchestrator Input Contract

```json
{
  "target_surface": {
    "name": "string",
    "surface_type": "cli | tui | http_api | rpc | file_db | agent_plugin | library_api",
    "entrypoint": "string (exact build/run command, URL, or public API invocation)",
    "workspace_or_state_paths": ["string"]
  },
  "acceptance_criteria": ["string (explicit, testable conditions required for release)"],
  "input_contract": "object (passed to input-adversary)",
  "concurrency_and_fault_profile": "object (passed to resilience-breaker)",
  "data_consistency_invariants": ["string (passed to resilience-breaker)"],
  "trust_boundaries": "object (passed to boundary-defender)",
  "fail_fast": false,
  "enable_defense_loop": false
}
```

---

## Execution Sequence

Execute every state in order. Never advance past a state whose completion condition is unmet.

### State 0 — `INIT` (Load Guardrails & Acceptance Criteria)

1. Load [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md) as the active constraint layer for this run and for every dispatched subagent.
2. Lock the explicit **Acceptance Criteria** for this task. If no acceptance criteria were supplied, derive concrete observable criteria from the target's public specification/CLI help/API contract and record them before running probes.
3. Verify the real artifact builds and starts cleanly using the target's native boundary. If build or startup fails, record an immediate `FAIL` probe and route directly to `FORENSICS_BRANCH`.

### State 1 — `E2E_BASELINE` (End-to-End Verification; Happy Path-Only Strictly Forbidden)

1. Execute the full **End-to-End / E2E** user journey across the real public boundary (Attack Class 1 in [../references/attack-matrix.md](../references/attack-matrix.md)):
   - Run the complete workflow from cold start through real persistence, exit cleanly, restart cold, and prove durable state survives.
   - Run the workflow twice (idempotency check) and verify zero duplicate corruption or stale lock failures.
2. **Prohibition of Happy Path-Only Testing**: Passing **Happy Path** execution is merely a baseline precondition and is **explicitly forbidden** as a sufficient basis for approval. Transition unconditionally to `S2: ADVERSARIAL_WAVE`.
3. If any E2E probe returns `FAIL` or `UNVERIFIED`, immediately trigger `FORENSICS_BRANCH`.

### State 2 — `ADVERSARIAL_WAVE` (Ordered Atomic Skill Dispatch)

When subagents are available, dispatch a **fresh Breaker subagent** (read-only on production code, zero shared implementation context) per target surface or attack wave. Execute the three Breaker Atomic Skills in sequence:

1. Invoke [../skills/input-adversary.md](../skills/input-adversary.md) with `target_surface`, `input_contract`, and `acceptance_criteria`.
2. Invoke [../skills/resilience-breaker.md](../skills/resilience-breaker.md) with `target_surface`, `concurrency_and_fault_profile`, `data_consistency_invariants`, and `acceptance_criteria`.
3. Invoke [../skills/boundary-defender.md](../skills/boundary-defender.md) with `target_surface`, `trust_boundaries`, and `acceptance_criteria`.

Collect each skill's structured `probe_results` and `summary` into the run ledger.

### Conditional Branch — `FORENSICS_BRANCH` (Zero-Skip Defect Capture)

**Trigger:** Whenever **any** step in `S1`, `S2`, or `S3` yields an anomaly, unexpected output, `probe_status: "FAIL"`, or `probe_status: "UNVERIFIED"`:

1. Immediately forbid skipping past the failure.
2. Force-invoke [../skills/defect-forensics.md](../skills/defect-forensics.md), passing `target_surface`, the failed/unverified `probe_results` entries, and `acceptance_criteria`.
3. Append the returned `defect_reports` to the run ledger.
4. **Wave Continuation Policy**:
   - When `fail_fast` is `false` (default): if the target remains reachable/restartable, complete the remaining probes in the current wave so all MREs are surfaced in one pass before entering `S4: FINAL_GATE`.
   - When `fail_fast` is `true`: halt further attack waves immediately after `defect-forensics` completes and transition straight to `S4: FINAL_GATE` with `REJECTED`.

### State 3 — `HELL_MODE_ROUND_2` (0-Bug Penalty Rule)

**Trigger:** Only when `S1` and `S2` finish with **`0 FAIL` and `0 UNVERIFIED`**.

1. Treat a zero-defect Round 1 as suspicious. Select the **3 highest-risk boundaries** of the target (e.g., persistence, concurrency/locking, untrusted parsing, crash recovery, or privilege isolation).
2. Execute 3 chained multi-fault probes combining at least two hostile conditions simultaneously per probe (per [../references/attack-matrix.md](../references/attack-matrix.md)).
3. Capture verbatim Evidence Contract output for every Hell-Mode probe. If any probe fails or is unverified, trigger `FORENSICS_BRANCH`.

### State 4 — `FINAL_GATE` (Strict Pass/Fail & Unverified = Fail)

Evaluate the complete run ledger against the locked **Acceptance Criteria** using **Strict Pass/Fail** and **Unverified = Fail**:

- **`APPROVED` (Strict Pass)**:
  - `total_failed == 0`
  - `total_unverified == 0`
  - Every item in `acceptance_criteria` is backed by live passing evidence
  - All 3 Breaker Atomic Skills completed their minimum probe counts
  - `S3: HELL_MODE_ROUND_2` completed with 3 passing chained probes
- **`REJECTED` (Strict Fail)**:
  - Any single `FAIL` probe, **OR**
  - Any single `UNVERIFIED` probe (**Unverified = Fail**), **OR**
  - Any unproven acceptance criterion or incomplete mandatory attack class.

List every check that could not be executed live under `Unverified Risk Zone` and count each as `UNVERIFIED (FAIL)`.

### Optional State 5 — `REGRESSION_DEFENSE_LOOP` (Fix Until Clean)

**Trigger:** Only when `enable_defense_loop` is `true` (user explicitly asked to attack and fix until clean) and `S4: FINAL_GATE` returned `REJECTED`.

1. Hand the `REJECTED` `defect_reports` packet to a **Builder** agent invoking [../skills/defense-remediation.md](../skills/defense-remediation.md).
2. Confirm the Builder returns `approval_status: "PENDING_FRESH_BREAKER"` with red-before-fix and green-after-fix zero-mock regression evidence.
3. Dispatch a **fresh Breaker** (zero shared implementation context) to re-run every failed MRE, `E2E_BASELINE`, and `HELL_MODE_ROUND_2` on all `touched_boundaries`.
4. Repeat until a fresh Breaker returns **`APPROVED`** at `S4: FINAL_GATE`.

---

## Final Gate Output Schema

```json
{
  "playbook": "zero-trust-e2e-gate",
  "mode": "Adversarial Testing / Red Teaming",
  "target_surface": "string",
  "gate_verdict": "APPROVED | REJECTED",
  "strict_pass_fail": "PASS | FAIL",
  "acceptance_criteria_results": [
    {
      "criterion": "string",
      "status": "PASS | FAIL | UNVERIFIED",
      "supporting_probe_ids": ["string"]
    }
  ],
  "totals": {
    "probes_executed": "integer",
    "passed": "integer",
    "failed": "integer",
    "unverified": "integer",
    "hell_mode_executed": "boolean"
  },
  "defect_reports": ["object (from defect-forensics)"],
  "unverified_risk_zone": [
    {
      "probe_id": "string",
      "reason": "string",
      "gate_effect": "UNVERIFIED = FAIL"
    }
  ]
}
```
