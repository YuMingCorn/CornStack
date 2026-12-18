# Atomic Skill: Defect Forensics

**Inherits:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md)
**Role Boundary:** Breaker (read-only on production code)

---

## Name

`defect-forensics`

---

## Purpose (Why)

Transform any failed or anomalous live probe into an airtight, actionable engineering diagnosis containing a single-step **Minimal Reproducible Example / MRE** and the underlying architectural or logic **Root Cause**, eliminating vague symptom reports.

---

## Input Schema

```json
{
  "target_surface": {
    "name": "string",
    "surface_type": "cli | tui | http_api | rpc | file_db | agent_plugin | library_api",
    "entrypoint": "string"
  },
  "failed_probes": [
    {
      "probe_id": "string",
      "attack_class": "string",
      "executed_action": "string",
      "raw_output": "string",
      "probe_status": "FAIL | UNVERIFIED",
      "unverified_reason": "string | null"
    }
  ],
  "acceptance_criteria": ["string"]
}
```

---

## Execution Rules

1. **Stateless Scope**: Analyze only the supplied `failed_probes`. Do not edit production code, apply workarounds, or decide whether to continue or halt the wider test run.
2. **Minimal Reproducible Example / MRE Reduction**:
   - Strip away every non-essential setup flag, payload field, or prior step until the smallest self-contained single-step (or minimal ordered) reproduction reliably triggers the exact failure.
   - Re-execute the reduced MRE against the real artifact to prove it reproduces deterministically, and attach the verbatim MRE output.
3. **Root Cause Analysis (Reject Surface Symptoms)**:
   - Trace the failure backward from the observed crash/corruption to the **first place in the system where state, validation, locking, or control flow went wrong**.
   - Explicitly reject surface descriptions (e.g., "crashed with null pointer" or "returned 500"). Identify the concrete file/module/symbol (when source is readable), violated invariant, and architectural or logic mechanism causing the defect.
4. **Regression Bar Specification**:
   - Define the exact zero-mock behavioral test specification that must go **red** against the current broken artifact and **green** after the root cause is fixed (following the Two-Edit Bar: breaks when behavior breaks, survives internal refactors).
5. **Unverified Handling**: If an input entry has `probe_status: "UNVERIFIED"`, document the exact environmental or interface blocker under `root_cause.mechanism` and specify the exact precondition required to run it live.

---

## Output Schema

```json
{
  "skill_name": "defect-forensics",
  "role": "Breaker",
  "defect_reports": [
    {
      "defect_id": "string (e.g., DEF-01)",
      "source_probe_id": "string",
      "severity": "CRITICAL | HIGH | MEDIUM",
      "user_impact": "string (concrete failure observed by a user or caller)",
      "minimal_reproducible_example": {
        "preconditions": ["string"],
        "steps": ["string (single-step or minimal ordered commands/actions)"],
        "expected_behavior": "string",
        "actual_behavior": "string",
        "reproduction_raw_output": "string (verbatim output proving the reduced MRE reproduces)"
      },
      "root_cause": {
        "first_bad_state_location": "string (file:line, module, or boundary component)",
        "violated_invariant": "string",
        "mechanism": "string (underlying architectural or logic cause—never a surface symptom)"
      },
      "regression_bar": {
        "test_boundary": "string (real CLI/HTTP/filesystem/public API boundary, zero mocks)",
        "red_condition": "string (how the test fails before fix)",
        "green_condition": "string (how the test passes after fix)"
      }
    }
  ]
}
```

---

## Self-Verification

Before returning output, verify every condition:
- [ ] Every item in `failed_probes` has a corresponding `defect_reports` entry linked by `source_probe_id`.
- [ ] Every `FAIL` defect has a re-executed `minimal_reproducible_example.reproduction_raw_output` proving deterministic reproduction.
- [ ] Every `root_cause.mechanism` explains the underlying architectural or logic failure rather than restating the error message.
- [ ] Every defect defines a zero-mock `regression_bar` with explicit `red_condition` and `green_condition`.
- [ ] Zero production source files were modified.
