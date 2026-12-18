---
name: adversarial-qa
description: "Run language-agnostic Zero-Trust three-layer adversarial QA (Guardrails + Atomic Skills + E2E Gate Playbook) against a real built artifact with 0-bug Hell-Mode Round 2 and optional Regression Defense Loop, returning a binary APPROVED or REJECTED verdict. Use only when the user types /adversarial-qa."
argument-hint: "[target path, CLI, API, or build/run command]"
disable-model-invocation: true
---

# Adversarial QA (Zero-Trust Three-Layer System)

This skill is a language-agnostic, three-layer adversarial verification framework built on strict **Separation of Concerns**. Do not duplicate principles or orchestration logic here—load each layer by role:

1. **System Guardrails (Immutable Constitution — Discipline Only)**
   - [guardrails/zero-trust-constitution.md](guardrails/zero-trust-constitution.md)
2. **Playbook / Orchestrator (Stateful Release Gate — Start Here)**
   - [playbooks/zero-trust-e2e-gate.md](playbooks/zero-trust-e2e-gate.md)
3. **Atomic Skills (Stateless, Single-Responsibility Units)**
   - Breaker — Input Attacks: [skills/input-adversary.md](skills/input-adversary.md)
   - Breaker — Stress & Destructive Resilience: [skills/resilience-breaker.md](skills/resilience-breaker.md)
   - Breaker — Boundary Hardening & Escape: [skills/boundary-defender.md](skills/boundary-defender.md)
   - Breaker — MRE & Root Cause Forensics: [skills/defect-forensics.md](skills/defect-forensics.md)
   - Builder Only — Regression Defense Remediation: [skills/defense-remediation.md](skills/defense-remediation.md)
4. **Domain Probe Catalog**
   - [references/attack-matrix.md](references/attack-matrix.md)

*(For static test-suite slop scanning before or alongside this gate, run `/test-slop-audit` or orchestrate both via `/corn-stack:corn-mode verify`.)*

## Entry Instruction

Load [guardrails/zero-trust-constitution.md](guardrails/zero-trust-constitution.md) first, then execute [playbooks/zero-trust-e2e-gate.md](playbooks/zero-trust-e2e-gate.md) end-to-end against the real built artifact.
