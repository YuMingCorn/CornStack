# Atomic Skill: Defense Remediation

**Inherits:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md)
**Role Boundary:** Builder ONLY (strictly forbidden for any Breaker agent)

---

## Name

`defense-remediation`

---

## Purpose (Why)

Execute the remediation phase of the **Regression Defense Loop**: patch verified defects at their true root cause with the smallest safe diff, lock every fix behind a zero-mock behavioral regression test, and hand off an unapproved packet for fresh Breaker re-verification.

---

## Input Schema

```json
{
  "target_surface": {
    "name": "string",
    "surface_type": "cli | tui | http_api | rpc | file_db | agent_plugin | library_api",
    "entrypoint": "string"
  },
  "defect_reports": [
    {
      "defect_id": "string",
      "source_probe_id": "string",
      "minimal_reproducible_example": {
        "preconditions": ["string"],
        "steps": ["string"],
        "expected_behavior": "string",
        "actual_behavior": "string"
      },
      "root_cause": {
        "first_bad_state_location": "string",
        "violated_invariant": "string",
        "mechanism": "string"
      },
      "regression_bar": {
        "test_boundary": "string",
        "red_condition": "string",
        "green_condition": "string"
      }
    }
  ]
}
```

---

## Execution Rules

1. **Stateless Builder Scope**: Operate strictly on the supplied `defect_reports`. Never declare a final release verdict or approve your own work.
2. **Red-First Regression Test**: For each defect, implement the zero-mock behavioral regression test specified in `regression_bar` using the target repo's native test framework and run it **before** editing production code to prove it goes **red** for the exact MRE.
3. **Root-Cause Minimal Patch**: Fix the defect at `root_cause.first_bad_state_location` with the smallest clean diff that restores `violated_invariant` (and strengthens boundary hardening where applicable). Never add silent catch-all workarounds, mock out the system under test, or weaken existing assertions.
4. **Green Verification**: Re-run the new regression test and the existing relevant test suite against the real artifact to prove the new test flips **green** with zero regressions.
5. **Fresh Breaker Handoff**: Emit a structured handoff packet listing every touched boundary and MRE so the Playbook can dispatch a **fresh Breaker** with zero shared implementation context.

---

## Output Schema

```json
{
  "skill_name": "defense-remediation",
  "role": "Builder",
  "approval_status": "PENDING_FRESH_BREAKER",
  "remediation_records": [
    {
      "defect_id": "string",
      "patched_files": ["string"],
      "root_cause_fix_summary": "string",
      "regression_test_file": "string",
      "red_before_fix_raw_output": "string",
      "green_after_fix_raw_output": "string"
    }
  ],
  "touched_boundaries": ["string"],
  "handoff_for_fresh_breaker": {
    "reverify_mre_ids": ["string"],
    "reverify_boundaries": ["string"]
  }
}
```

---

## Self-Verification

Before returning output, verify every condition:
- [ ] Every `defect_id` in `defect_reports` has a matching entry in `remediation_records`.
- [ ] Every remediation record contains verbatim `red_before_fix_raw_output` and `green_after_fix_raw_output` from a zero-mock test.
- [ ] `approval_status` is set to `"PENDING_FRESH_BREAKER"` (never `APPROVED` or `PASS`).
- [ ] No mock-slop, tautological assertions, or weakened existing tests were introduced.
