# Corn Stack Roadmap (7-Theme Map)

Tracks how `corn-stack` evolves toward a `pstack`-grade, strictly language-agnostic library while keeping `skills/` flat per [ADR 0001](adr/0001-layered-skill-boundaries.md) and enforcing the intake bar in [ADR 0004](adr/0004-distillation-meta-loop.md).

## 7 Core Themes & Current Coverage

| # | Theme | Core Question | Current Coverage | High-Leverage Gaps (Candidate Additions) |
|---|---|---|---|---|
| 1 | **Framing & Premises** | Are we solving the right problem? | `/lexicon`, `/drill-with-docs`, `/first-principle`, `principle-lead-with-structure` | Impact/blast-radius analysis before risky edits; `how`/`why` read-only tracing cadence |
| 2 | **Design & Boundaries** | Are boundaries and data shapes clean? | `/arch-audit`, `/ast-grep-guard`, `/create-diagram` | Domain-modeling & boundary-discipline leaf guidance; state-machine modeling; competing-prototype comparison |
| 3 | **Implementation & Subtraction** | What is the smallest clean diff? | `/forge` (`prune`), `build` & `bugfix` playbooks | Explicit subtract-before-add / legacy-API deletion checklist; idempotency checks |
| 4 | **Verification & Proof** | How do we prove it really works? | `/test-slop-audit`, `/adversarial-qa`, `/harness-audit`, `/fix-and-guard`, `/forge` (`props`/`prove`), `principle-verify-with-evidence`, `principle-measure-before-changing`, `tests/` | Project-local verification skill generator (equivalent to `create-verification-skill`) |
| 5 | **Review & Anti-Slop** | How do we strip blind spots and noise? | `corn-checker`, `principle-fresh-independent-review`, `/test-slop-audit`, `/doc-write`, `/explain-back` | Comment/diff slop pruning (`no-comments` equivalent); multi-angle adversarial review |
| 6 | **Orchestration & Delivery** | How do we parallelize and hand off safely? | `/corn-mode`, `worker.md`, 5 playbooks (incl. `handoff.md`), `/triage`, `/canary-pilot`, `/setup-corn-stack`, `principle-proportional-agent-steering`, `principle-gate-irreversible-actions` | Auditable long-run checkpoints; git worktree isolation conventions |
| 7 | **Meta-Loop (Distillation)** | How do real lessons feed back safely? | `/reflect` (with Context-File Ablation), `evals/`, `check.ps1` (index & per-layer parity), ADR 0004 | Expand paired `evals/<skill-name>.md` as skills are touched or pruned |

## Audit Boundary: `/arch-audit` vs. `/harness-audit`

- **`/arch-audit` (Theme 2 — Static Code Architecture):** Inspects module boundaries, dependency direction, cycles, complexity, evolutionary coupling, and static CI fitness functions.
- **`/harness-audit` (Theme 4 — LLM / Inference / Tool / Grader Runtime Boundary):** Inspects model-facing and engine-facing behavior invisible to static AST checks—Turn-1 KV-cache prefix stability, cold-prefix `(system + active_tools)` token economics, built-in prompt/subagent steering coherence (backed by `principle-proportional-agent-steering`), and offline benchmark grader fidelity against real dataset rows.

## Rollout Waves

### Wave 1 — Distillation Meta-Loop (**Complete**)
- [x] ADR 0004 locking `/reflect`, 3-tier routing, `>= 2` hits / high-cost bar, language-agnostic scope, privacy boundary, `evals/`, and event-driven pruning.
- [x] `/reflect` read-only skill (`skills/reflect/SKILL.md`) with sanitized cross-repo proposal output.
- [x] Repo-root `evals/` convention with initial paired eval (`evals/reflect.md`), checked for broken links by `check.ps1` and excluded from `targets/`.

### Wave 2 — Everyday Engineering Gaps (Pull only on `>= 2` real incidents)
- [ ] Blast-radius pre-edit assessment (decide: extend `build`/`arch-audit` playbook vs. standalone skill).
- [ ] Project-local verification skill generator (bootstraps a real-artifact `verify-*` recipe for any repo).
- [ ] Domain-modeling / boundary-discipline rule (decide: leaf principle vs. playbook section).

### Wave 3 — Delivery & Hygiene (Pull only on `>= 2` real incidents)
- [ ] Diff/comment slop pruning checklist or script.
- [x] Session pause/pickup handoff pattern for long multi-session tasks (`skills/corn-mode/playbooks/handoff.md`).
- [ ] Multi-angle design/code interrogation playbook.

## Pruning Triggers (ADR 0004)

Review a skill or principle for compression or removal whenever:
1. A paired eval under `evals/` shows no measurable lift over baseline.
2. Two skills overlap on the same natural-language trigger.
3. Preparing a minor or major version release.
