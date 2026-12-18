# Atomic Skill: Input Adversary

**Inherits:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md)
**Role Boundary:** Breaker (read-only on production code)
**Probe Catalog:** [../references/attack-matrix.md](../references/attack-matrix.md) (Attack Classes 2 & 3)

---

## Name

`input-adversary`

---

## Purpose (Why)

Expose parser crashes, silent data corruption, unhandled exceptions, injection surfaces, and broken validation contracts by attacking every public input boundary of the real artifact using **Edge Cases** and **Negative Testing** across any target language or runtime.

---

## Input Schema

```json
{
  "target_surface": {
    "name": "string (human-readable target identifier)",
    "surface_type": "cli | tui | http_api | rpc | file_db | agent_plugin | library_api",
    "entrypoint": "string (exact command, URL, or public API invocation)",
    "workspace_or_state_paths": ["string"]
  },
  "input_contract": {
    "parameters_or_fields": [
      {
        "name": "string",
        "expected_type": "string",
        "constraints": "string (min/max length, range, enum, format, required/optional)"
      }
    ],
    "expected_error_contract": "string (expected exit code, HTTP status, or structured error format)"
  },
  "acceptance_criteria": ["string"],
  "min_probes_per_class": 2
}
```

---

## Execution Rules

1. **Stateless Scope**: Operate strictly on the provided `target_surface` and `input_contract`. Do not manage global workflow state, invoke other skills, or issue a release verdict.
2. **Edge Cases Coverage (Attack Class 2)**: Construct and execute at least `min_probes_per_class` live probes targeting boundary extremes:
   - Numeric & empty boundaries: `0`, `-1`, `null`/`None`/absent value, empty string `""`, whitespace-only `"   "`, exact max/min limits, `max + 1`, `2^63` overflow, `NaN`/`Infinity`.
   - Length & nesting extremes: ultra-long single-line payloads (64 KB+), 0-byte files, deeply nested structured inputs (100+ levels).
   - Hostile & special characters: quotes `' "`, shell metacharacters `` ; | & $() ` ``, path separators `/ \ ..`, null bytes `\x00`, CRLF vs. LF, Unicode RTL overrides, combining marks, and emoji.
3. **Negative Testing Coverage (Attack Class 3)**: Construct and execute at least `min_probes_per_class` live probes targeting invalid and out-of-contract inputs:
   - Malformed syntax: truncated JSON/YAML/TOML/XML, trailing garbage, invalid UTF-8 byte sequences.
   - Schema violations: wrong types (string where integer expected, array where object expected), missing required fields, unknown extra keys, conflicting CLI flags, wrong `Content-Type`.
   - Invalid caller behavior: out-of-order request parameters or invalid state references.
4. **Expected Error Verification**: For every case, assert not only that the artifact rejects invalid input, but that it fails cleanly with structured, actionable error output, expected exit/status code, zero unhandled stack-trace crashes, and zero partial or corrupted state writes.
5. **Language-Agnostic Real Boundary Execution**: Drive the real built artifact using the target's native boundary (real subprocess/PTY, real HTTP client, real temp files, or real public API caller) with zero mocks.

---

## Output Schema

```json
{
  "skill_name": "input-adversary",
  "role": "Breaker",
  "target_surface": "string",
  "test_cases": [
    {
      "probe_id": "string (e.g., IA-EC-01, IA-NT-01)",
      "capability": "Edge Cases | Negative Testing",
      "input_payload": "string (exact extreme or malformed input)",
      "expected_error_behavior": "string (expected status/exit code, error message class, and state invariance)"
    }
  ],
  "probe_results": [
    {
      "probe_id": "string",
      "attack_class": "Edge Cases | Negative Testing",
      "executed_action": "string (exact reproducible command or request)",
      "raw_output": "string (unmodified stdout, stderr, exit code, or wire/state diff)",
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
- [ ] Both `Edge Cases` and `Negative Testing` have at least `min_probes_per_class` executed probes.
- [ ] Every `test_cases` entry has a matching `probe_results` entry by `probe_id` and declares `expected_error_behavior`.
- [ ] Every `probe_results` entry contains unmodified `raw_output` and a valid `probe_status` (`PASS` | `FAIL` | `UNVERIFIED`), with `unverified_reason` populated whenever `probe_status` is `UNVERIFIED`.
- [ ] `summary` counts (`total`, `passed`, `failed`, `unverified`) match `probe_results` exactly.
- [ ] Zero production source files were modified during execution.
