# Atomic Skill: `boundary-defender`

**Inherits:** [../guardrails/zero-trust-constitution.md](../guardrails/zero-trust-constitution.md) | **Role:** Breaker (read-only) | **Catalog:** [../references/attack-matrix.md](../references/attack-matrix.md) (Class 5)

## Input

`target_surface`, `trust_boundaries` (`allowed_root_paths`, `auth_or_role_model`, `untrusted_inputs`), `acceptance_criteria`, `min_probes` (default `2`).

## Rules

1. **Stateless scope:** Test only `target_surface` against `trust_boundaries`. Do not chain other skills or issue a release verdict.
2. **Filesystem & environment escape:** Test path traversal (`../../outside`, encoded traversal, mixed `\ /`), symlinks pointing outside `allowed_root_paths`, Windows UNC/drive jumps, case-collision filenames, read-only dirs, missing `$HOME`/`$USERPROFILE`, unwritable temp dirs, and stale dead-PID locks.
3. **Auth, privilege & execution boundaries:** Test unauthenticated, wrong-role, expired-credential, or cross-tenant calls where `auth_or_role_model` applies, plus untrusted config/manifest/filename/prompt payloads attempting command injection or arbitrary file I/O.
4. **Hardening bar:** `PASS` only when the artifact blocks the escape with a safe, non-leaking error (no secret/stack disclosure, zero side effects outside `allowed_root_paths`).
5. **Safe sandbox:** Run escape probes against disposable sentinel files in a controlled temp workspace so breaches are observable without harming host data.

## Output

Return JSON with `skill_name: "boundary-defender"`, `role: "Breaker"`, `target_surface`, `hardening_checks` (`probe_id`, `boundary_type`: `filesystem_isolation | auth_privilege | env_resilience | untrusted_payload`, `escape_vector`, `expected_defense`), `probe_results` (per Constitution), and `summary`.

## Check Before Returning

- At least `min_probes` live probes executed, `hardening_checks` maps 1:1 to `probe_results`, sentinel-file checks have raw output, `summary` matches counts, and zero production files changed.
