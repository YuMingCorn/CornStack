---
name: adversarial-qa
description: "Run language-agnostic Zero-Trust three-layer adversarial QA (Guardrails + Atomic Skills + E2E Gate Playbook) against a real built artifact with 0-bug Hell-Mode Round 2 and optional Regression Defense Loop, returning a binary APPROVED or REJECTED verdict. Use only when the user types /adversarial-qa."
argument-hint: "[optional target or leave blank to auto-detect]"
disable-model-invocation: true
---

# Adversarial QA (Zero-Trust Three-Layer System)

Language-agnostic black-box verification framework. Load each layer by role; do not duplicate rules across layers:

1. **Guardrails (Discipline & Evidence Contract):** [references/constitution.md](references/constitution.md)
2. **Orchestrator Playbook (Start Here):** [references/e2e-gate.md](references/e2e-gate.md)
3. **Atomic Probes & Remediation:**
   - Breaker — Input Attacks: [references/probes/input-adversary.md](references/probes/input-adversary.md)
   - Breaker — Stress & Resilience: [references/probes/resilience-breaker.md](references/probes/resilience-breaker.md)
   - Breaker — Boundary Escape: [references/probes/boundary-defender.md](references/probes/boundary-defender.md)
   - Breaker — MRE & Root Cause: [references/probes/defect-forensics.md](references/probes/defect-forensics.md)
   - Builder Only — Remediation: [references/probes/defense-remediation.md](references/probes/defense-remediation.md)
4. **Probe Catalog:** [references/attack-matrix.md](references/attack-matrix.md)

*(Run a static test-suite audit first or alongside this gate to rule out mock-slop.)*

## Entry

If the user passes no target or build command, inspect the workspace to detect the built artifact and entrypoint first (ask one concise question only if multiple runnable targets exist). Load [references/constitution.md](references/constitution.md) first, then run [references/e2e-gate.md](references/e2e-gate.md) against the real built artifact.
