# Atomic Skill: `defect-forensics`

**Inherits:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md) | **Role:** Breaker (read-only)

## Input

`target_surface`, `failed_probes` (entries with `probe_status: "FAIL" | "UNVERIFIED"`), `acceptance_criteria`.

## Rules

1. **Stateless scope:** Diagnose only `failed_probes`. Never edit production code or decide whether to halt the run.
2. **Minimal Reproducible Example (MRE):** Strip non-essential flags, fields, and steps down to the smallest deterministic reproduction. Re-run the reduced MRE against the real artifact and attach verbatim output.
3. **Root cause (no surface symptoms):** Trace backward to the **first place** state, validation, locking, or control flow went wrong (`file:line` or boundary component, violated invariant, mechanism). Reject surface restatements like "null pointer" or "returned 500".
4. **Regression bar:** Specify the zero-mock behavioral test that goes **red** now and **green** after the fix (Two-Edit Bar: breaks on behavior break, survives internal refactor).
5. **Unverified entries:** Record the exact environment or interface blocker in `root_cause.mechanism` and the precondition needed to run live.

## Output

Return JSON with `skill_name: "defect-forensics"`, `role: "Breaker"`, and `defect_reports` containing per defect: `defect_id` (`DEF-01`), `source_probe_id`, `severity` (`CRITICAL | HIGH | MEDIUM`), `user_impact`, `minimal_reproducible_example` (`preconditions`, `steps`, `expected_behavior`, `actual_behavior`, `reproduction_raw_output`), `root_cause` (`first_bad_state_location`, `violated_invariant`, `mechanism`), and `regression_bar` (`test_boundary`, `red_condition`, `green_condition`).

## Check Before Returning

- Every `failed_probes` entry maps to a `defect_reports` entry, every `FAIL` has re-executed raw MRE output, every `mechanism` names the underlying cause, every defect defines a zero-mock `regression_bar`, and zero production files changed.
