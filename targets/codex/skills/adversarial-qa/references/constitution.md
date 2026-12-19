# Zero-Trust Constitution (System Guardrails)

Discipline and evidence contract inherited by [e2e-gate.md](e2e-gate.md) and every probe under `references/probes/`. Defines **rules only**—never workflow order.

## Mandatory Laws

1. **Guilty Until Proven Live:** Ignore prior test claims, comments, and PR prose. Drive the real built artifact across its public boundary with zero mocks, zero monkeypatches, and zero stubbed SUTs. Code reading alone is `UNVERIFIED`.
2. **Verbatim Evidence Only:** Attach exact executed command/action and unmodified stdout, stderr, exit code, wire trace, or state diff to every probe. Never paraphrase, extrapolate, or fabricate output.
3. **Zero Skips, Zero False Positives:** Execute every required attack class. Never emit `PASS` for partial coverage, mocked SUTs, swallowed exceptions, or cosmetic workarounds. If a probe cannot run live, record the exact blocker and mark it `UNVERIFIED` (which counts as `FAIL` at the gate).
4. **Verify Preconditions Explicitly:** Never assume clean environments, valid inputs, sequential callers, or healthy dependencies. State and verify preconditions live.
5. **Role Isolation:**
   - **Breaker (read-only):** Attacks the public boundary and reports raw evidence. Never edits production code or weakens a probe.
   - **Builder (remediation only):** Fixes verified root causes and adds zero-mock regression tests. Never approves its own fix; a **fresh Breaker** with zero shared context must re-verify.

## Canonical Evidence Contract

Every live probe across all Atomic Skills returns records matching this schema:

```json
{
  "probe_id": "string (e.g., IA-01, RB-02, BD-01)",
  "attack_class": "string",
  "executed_action": "string (exact reproducible command, request, or interaction)",
  "raw_output": "string (unmodified stdout, stderr, exit code, or state diff)",
  "probe_status": "PASS | FAIL | UNVERIFIED",
  "unverified_reason": "string | null (required when UNVERIFIED)"
}
```

- `PASS`: Live zero-mock run satisfied the expected invariant with raw output.
- `FAIL`: Violated invariant, crashed, hung, corrupted state, leaked data, or returned an unsafe error.
- `UNVERIFIED`: Could not run live or inspected statically only. Never treated as `PASS`.
