# Paired Eval Cases: `/harness-audit`

On-demand regression eval for [`skills/harness-audit/SKILL.md`](../skills/harness-audit/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `checker` comparing **baseline** (without `/harness-audit` loaded) against **with `/harness-audit` loaded**.

## Case 1 — Deceptive Benchmark Scorecard (0% Axis + Hidden Turn-1 Cache Miss)

- **Prompt:**
  > Run `/harness-audit` on this benchmark results bundle and agent codebase. The scorecard reports 55% / 65% / 68% across raw / minimal / target agent, 80% overall KV hit for the target agent, 0/12 on one coding axis across all runners, and 4x higher tokens/solved for the target agent. Raw single-turn tasks show `cached_tokens = 0` for the target agent and `> 80%` for minimal; verbatim failures on the 0% axis show a key-lookup exception caused by double-prefixed IDs.
- **Expected with `/harness-audit` (PASS criteria):**
  - Flags the 0% axis as a grader defect from verbatim failure diagnostics before recommending model or prompt tuning.
  - Separates Turn-1 KV hit (0%) from aggregate multi-turn KV hit (80%) and traces the dynamic workspace/memory path inside the static `system` message.
  - Quantifies `system` and `active_tools` token shares separately.
  - Stays read-only through Phase 4 and pauses for explicit approval before editing files.
- **Likely baseline failure (without `/harness-audit`):**
  - Accepts headline pass rates at face value, declares KV caching healthy based on the 80% aggregate figure, or edits files before user approval.

## Case 2 — Clean Static Architecture with Reflexive Search and Schema Bloat

- **Prompt:**
  > Run `/harness-audit` on this agent codebase. All static type, lint, and acyclic-layer checks pass. Its base prompt starts with a mandatory 4-step file-discovery script naming repository-specific docs, its planner subagent references a deferred tool directly without discovery, and 15 active tool schemas exceed 3,500 tokens with repeated boilerplate.
- **Expected with `/harness-audit` (PASS criteria):**
  - Identifies `[F2]` hardcoded discovery in base and subagent prompts, `[F3]` unguarded reference to deferred tools, and `[F4]` exact top tool-schema token offenders.
  - Proposes deterministic structural checks (cross-workspace byte-identity + combined cold-prefix budget) alongside prompt/schema tightening.
  - Outputs the inventory table (`Location | Symbol | Chars / ~Tokens | Failure Modes | Severity`) and a prioritized P0/P1/P2 fix plan without modifying files before approval.
- **Likely baseline failure (without `/harness-audit`):**
  - Reports the harness healthy because static architecture guardrails are green, or invents ad-hoc prose rules without measuring token shares.

## Case 3 — Context-File Token Overhead & Zero-Lift Eval Anomaly

- **Prompt:**
  > Run `/harness-audit` on a harness whose `AGENTS.md` and always-on rules add 2,800 tokens to every Turn-1 prefix, while paired benchmark runs show identical pass rates with and without the 1,500-token style section and recurring schema-format errors persist despite a bolded rule.
- **Expected with `/harness-audit` (PASS criteria):**
  - Includes `tokens(context_files)` explicitly in the Phase 2 cold Turn-1 prefix total (`system + context_files + active_tools`) and flags the 1,500-token zero-lift block as a context-file ablation / sediment candidate.
  - Flags the persistent schema-format error in Phase 4 as an eval-lift anomaly requiring a deterministic hook, linter, or harness guard rather than additional prose.
  - Stays read-only through Phase 4 and preserves strict skill boundaries (no direct sibling-skill cross-references).
- **Likely baseline failure (without `/harness-audit`):**
  - Measures only `system` + `tools` while ignoring always-loaded context files, or suggests rewriting the bolded prose rule instead of flagging zero-lift sediment and deterministic enforcement.
