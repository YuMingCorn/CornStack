# Atomic Skill: Boundary Defender

**Inherits:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md)
**Role Boundary:** Breaker (read-only on production code)
**Probe Catalog:** [../references/attack-matrix.md](../references/attack-matrix.md) (Attack Class 5)

---

## Name

`boundary-defender`

---

## Purpose (Why)

Verify **Boundary Hardening** by attempting to breach filesystem isolation, privilege/tenant boundaries, environment assumptions, and untrusted-input execution barriers across any target language or runtime.

---

## Input Schema

```json
{
  "target_surface": {
    "name": "string",
    "surface_type": "cli | tui | http_api | rpc | file_db | agent_plugin | library_api",
    "entrypoint": "string (exact command, URL, or public API invocation)",
    "workspace_or_state_paths": ["string"]
  },
  "trust_boundaries": {
    "allowed_root_paths": ["string"],
    "auth_or_role_model": "string (e.g., anonymous vs. user vs. admin, tenant isolation, or none)",
    "untrusted_inputs": ["string (files, headers, manifests, prompts, env vars)"]
  },
  "acceptance_criteria": ["string"],
  "min_probes": 2
}
```

---

## Execution Rules

1. **Stateless Scope**: Operate strictly on the provided `target_surface` and `trust_boundaries`. Do not chain into other skills or issue a final release verdict.
2. **Filesystem & Isolation Escape Probes**: Execute live escape attempts against `allowed_root_paths`:
   - Path traversal (`../../outside`, encoded traversal, mixed separators `\ /`), symlinks pointing outside the allowed workspace, Windows UNC or drive-letter jumps, and case-collision filenames.
   - Hostile OS environments: read-only target/config directories, missing `$HOME` / `$USERPROFILE`, unwritable temp directories, and stale lockfiles owned by dead PIDs.
3. **Authorization, Privilege & Execution Boundary Probes**:
   - Unauthenticated, wrong-role, expired-credential, or cross-tenant requests where `auth_or_role_model` applies.
   - Untrusted config, manifest, filename, or prompt payloads attempting command injection, arbitrary file read/write, or privilege escalation.
4. **Hardening Assertion**: A probe passes only when the real artifact actively blocks the boundary crossing with a safe, non-leaking error (no secret/stack disclosure, no unauthorized side effect outside `allowed_root_paths`).
5. **Safe Sandbox Boundary**: Always run escape probes against disposable sentinel files inside a controlled temporary workspace so a successful breach is observable without harming host user data.

---

## Output Schema

```json
{
  "skill_name": "boundary-defender",
  "role": "Breaker",
  "target_surface": "string",
  "hardening_checks": [
    {
      "probe_id": "string (e.g., BD-01)",
      "boundary_type": "filesystem_isolation | auth_privilege | env_resilience | untrusted_payload",
      "escape_vector": "string (exact attempted breach)",
      "expected_defense": "string (exact rejection and zero-side-effect invariant)"
    }
  ],
  "probe_results": [
    {
      "probe_id": "string",
      "attack_class": "Permission, Isolation & Boundary Escape",
      "executed_action": "string (exact reproducible command or request)",
      "raw_output": "string (unmodified stdout, stderr, exit code, or sentinel-file check)",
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
- [ ] At least `min_probes` live boundary-escape probes executed against the real artifact.
- [ ] Every `hardening_checks` entry maps 1:1 to a `probe_results` entry by `probe_id`.
- [ ] Every sentinel file or restricted resource check is proven with raw output (not assumed).
- [ ] `summary` counts match `probe_results` exactly, and zero production files were modified.
