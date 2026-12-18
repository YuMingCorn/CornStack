---
name: adversarial-qa
description: "Run language-agnostic Zero-Trust three-layer adversarial QA (Guardrails + Atomic Skills + E2E Gate Playbook) against a real built artifact with 0-bug Hell-Mode Round 2 and optional Regression Defense Loop, returning a binary APPROVED or REJECTED verdict. Use only when the user types /adversarial-qa."
argument-hint: "[target path, CLI, API, or build/run command]"
disable-model-invocation: true
---

# Adversarial QA (Zero-Trust Three-Layer System)

Language-agnostic black-box verification framework. Load each layer by role; do not duplicate rules across layers:

1. **Guardrails (Discipline & Evidence Contract):** [guardrails/zero-trust-constitution.md](guardrails/zero-trust-constitution.md)
2. **Orchestrator Playbook (Start Here):** [playbooks/zero-trust-e2e-gate.md](playbooks/zero-trust-e2e-gate.md)
3. **Atomic Skills:**
   - Breaker — Input Attacks: [skills/input-adversary.md](skills/input-adversary.md)
   - Breaker — Stress & Resilience: [skills/resilience-breaker.md](skills/resilience-breaker.md)
   - Breaker — Boundary Escape: [skills/boundary-defender.md](skills/boundary-defender.md)
   - Breaker — MRE & Root Cause: [skills/defect-forensics.md](skills/defect-forensics.md)
   - Builder Only — Remediation: [skills/defense-remediation.md](skills/defense-remediation.md)
4. **Probe Catalog:** [references/attack-matrix.md](references/attack-matrix.md)

*(For static test-suite slop scanning before or alongside this gate, run `/test-slop-audit` or `/corn-stack:corn-mode verify`.)*

## Entry

Load [guardrails/zero-trust-constitution.md](guardrails/zero-trust-constitution.md) first, then run [playbooks/zero-trust-e2e-gate.md](playbooks/zero-trust-e2e-gate.md) against the real built artifact.
