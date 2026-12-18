# Atomic Skill: `input-adversary`

**Inherits:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md) | **Role:** Breaker (read-only) | **Catalog:** [../references/attack-matrix.md](../references/attack-matrix.md) (Classes 2 & 3)

## Input

`target_surface`, `input_contract` (`parameters_or_fields`, `expected_error_contract`), `acceptance_criteria`, `min_probes_per_class` (default `2`).

## Rules

1. **Stateless scope:** Attack only the provided `target_surface` and `input_contract`. Do not invoke other skills or issue a release verdict.
2. **Edge Cases (Class 2, >= `min_probes_per_class` live probes):**
   - Numeric/empty: `0`, `-1`, `null`/absent, `""`, `"   "`, exact min/max, `max + 1`, `2^63` overflow, `NaN`/`Infinity`.
   - Length/nesting: 64 KB+ single-line payloads, 0-byte files, 100+ level nesting.
   - Hostile chars: `' "`, shell metachars `` ; | & $() ` ``, `/ \ ..`, `\x00`, CRLF/LF, Unicode RTL overrides, combining marks, emoji.
3. **Negative Testing (Class 3, >= `min_probes_per_class` live probes):**
   - Malformed syntax: truncated JSON/YAML/TOML/XML, trailing garbage, invalid UTF-8 bytes.
   - Schema violations: wrong types, missing required fields, unknown extra keys, conflicting CLI flags, wrong `Content-Type`, out-of-order state references.
4. **Clean failure bar:** Assert structured, actionable error output, expected exit/status code, zero unhandled stack traces, and zero partial/corrupted state writes.

## Output

Return JSON with `skill_name: "input-adversary"`, `role: "Breaker"`, `target_surface`, `test_cases` (`probe_id`, `capability`: `Edge Cases | Negative Testing`, `input_payload`, `expected_error_behavior`), `probe_results` (per Constitution Evidence Contract), and `summary` (`total`, `passed`, `failed`, `unverified`).

## Check Before Returning

- Both classes met `min_probes_per_class`, every `test_cases` item matches `probe_results` 1:1 with raw output, `summary` matches counts, and zero production files changed.
