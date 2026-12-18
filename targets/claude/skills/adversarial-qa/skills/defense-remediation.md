# Atomic Skill: `defense-remediation`

**Inherits:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md) | **Role:** Builder ONLY (forbidden for Breakers)

## Input

`target_surface`, `defect_reports` (from `defect-forensics`).

## Rules

1. **Stateless Builder scope:** Fix only the supplied `defect_reports`. Never declare a final verdict or approve your own work.
2. **Red-first regression test:** Implement the zero-mock behavioral test from `regression_bar` and run it **before** editing production code to capture raw **red** output.
3. **Minimal root-cause patch:** Fix at `root_cause.first_bad_state_location` with the smallest clean diff that restores `violated_invariant`. Never add catch-all workarounds, mock the SUT, or weaken existing assertions.
4. **Green check:** Re-run the new regression test and relevant existing tests against the real artifact to capture raw **green** output.
5. **Fresh Breaker handoff:** List all `touched_boundaries` and `reverify_mre_ids` so the Playbook can dispatch a **fresh Breaker** with zero shared context.

## Output

Return JSON with `skill_name: "defense-remediation"`, `role: "Builder"`, `approval_status: "PENDING_FRESH_BREAKER"`, `remediation_records` (`defect_id`, `patched_files`, `root_cause_fix_summary`, `regression_test_file`, `red_before_fix_raw_output`, `green_after_fix_raw_output`), `touched_boundaries`, and `handoff_for_fresh_breaker` (`reverify_mre_ids`, `reverify_boundaries`).

## Check Before Returning

- Every `defect_id` has a remediation record with verbatim red-before-fix and green-after-fix zero-mock output, `approval_status` is `"PENDING_FRESH_BREAKER"`, and zero test slop was introduced.
