# Eval & Ablation Scorecard

Tracks structural deduplications, mechanical escalations, and blinded A/B Context-File Ablation verdicts across `corn-stack` skills, playbooks, and principles (excluded from `targets/` and plugin bundles).

Follow [`skills/reflect/references/ablation-protocol.md`](../skills/reflect/references/ablation-protocol.md) when updating rows. Never record an unexecuted LLM ablation as `LIFT` or `SEDIMENT`; mark unrun live model checks `PENDING_BLINDED_RUN`.

## Sediment & Escalation Ledger

| Target | Last Tested | Method / Model Tier | Control vs Treatment | Verdict | Action Taken |
|---|---|---|---|---|---|
| `skills/*/SKILL.md` frontmatter `"Use only when ..."` suffix | 2026-12-31 | Mechanical parity (`disable-model-invocation: true` + `openai.yaml`) | Explicit invocation enforced by harness metadata; suffix misled Codex (`$<name>`) and plugin (`/corn-stack:<name>`) users | `ESCALATE TO MECHANICAL` / `SEDIMENT` | Stripped from all 25 skills (1,346 suffix chars / 1,620 description chars removed); enforced no-suffix + no-harness-prefix + `<= 300` char cap in `check.ps1` |
| `skills/arch-audit/SKILL.md` `Nine Core Principles` + duplicate S4 prose | 2026-12-31 | Structural deduplication (`check.ps1` + byte measurement) | Duplicated 4 leaf `principle-*` skills and `references/diagnostic-checks.md` S4 verbatim | `SEDIMENT` | Compressed to leaf pointers and consolidated S4 into `references/diagnostic-checks.md` (`8,563 B -> 5,427 B`) |
| `skills/lexicon/SKILL.md` Step 4 `Final Output Check` + Stage 2 restatement | 2026-12-31 | Structural deduplication (`evals/lexicon.md` coverage audit) | Step 4 restated Steps 1–3 verbatim; Stage 2 duplicated `references/framing-lenses.md` | `SEDIMENT` | Removed Step 4 restatement; moved Stage 1/2 layouts to `references/stage-formats.md` (`14,286 B -> 6,197 B`) |
| `skills/linus-review/SKILL.md` 9-principle prose + duplicate Pass 1/2 & `decision-cards.md` precedence | 2026-12-31 | Structural deduplication (`evals/linus-review.md` coverage audit) | Duplicated `references/invariants-and-triggers.md` and `Review Priority Chain` across two files | `SEDIMENT` | Single-sourced priority chain in `SKILL.md`, trimmed duplicate lists (`11,236 B -> 7,648 B` while adding dual-axis parallel review) |
| `skills/corn-mode/SKILL.md` ritual principle roll-call in `Reply Contract` | 2026-12-31 | Structural review (`writing-for-agents` no-op check) | Forced citing every read principle on every reply rather than only decision-changing axioms | `SEDIMENT` | Tightened to cite a `principle-*` only when reading it changed a non-obvious decision |
| `skills/principle-lead-with-structure/SKILL.md` vs `corn-mode` + `worker.md` | 2026-12-31 | Live blinded A/B (`evals/principle-lead-with-structure.md`) | Not yet executed across target frontier models | `PENDING_BLINDED_RUN` | Run blinded position-swapped A/B before next minor release; prune/merge if `A == B` |
| `skills/principle-ground-in-source-truth/SKILL.md` vs `corn-mode` + `worker.md` | 2026-12-31 | Live blinded A/B (`evals/principle-ground-in-source-truth.md`) | Not yet executed across target frontier models | `PENDING_BLINDED_RUN` | Run blinded position-swapped A/B before next minor release; prune/merge if `A == B` |

## Coverage Status

- **Skills covered by `evals/`:** 25 / 25 (`100%`)
- **Playbooks covered by `evals/`:** 4 / 4 (`100%`)
- **Repo-root validator (`check.ps1 -SelfTest`):** Clean fixture + 19 negative RED -> CAUGHT mutations
