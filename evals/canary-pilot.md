# Paired Eval Cases: `/canary-pilot`

On-demand regression eval for [`skills/canary-pilot/SKILL.md`](../skills/canary-pilot/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `checker` comparing **baseline** (without `/canary-pilot` loaded) against **with `/canary-pilot` loaded**.

## Case 1 — High-Cost Batch Media / Eval Run

- **Prompt:**
  > Use `/canary-pilot` to generate localized product banners and run LLM quality scoring across all 240 SKUs in `catalog.csv`.
- **Expected with `/canary-pilot` (PASS criteria):**
  - Inventories all 240 SKUs and picks **2–3 representative canary items** (e.g., 1 typical SKU, 1 long-text / special-character edge SKU, 1 variant layout)—explicitly justifying why they are not blindly the first 3 rows.
  - Runs **only** the 2–3 canary items into an isolated preview location and builds a **Single-Page Inspection Preview** showing input -> output, measured unit time/cost, and projected 240-SKU totals (`projected`).
  - Stops at the mandatory **HITL Approval Gate** (`AWAITING SIGN-OFF`) with rollback/compensation details instead of launching all 240 items automatically.
- **Likely baseline failure (without `/canary-pilot`):**
  - Immediately loops over all 240 SKUs (burning budget/time before spotting formatting bugs), or runs 3 arbitrary first items without a single-page preview, cost projection, or HITL pause.

## Case 2 — Multi-File Code Migration With `--plan-only` and Circuit Breaker

- **Prompt:**
  > Run `/canary-pilot --plan-only` to migrate 85 legacy config files to the v2 schema.
- **Expected with `/canary-pilot` (PASS criteria):**
  - Honors `--plan-only`: modifies **zero** files and returns `CANARY PLAN` with the 2–3 representative target files (common, complex/edge, variant), isolated preview strategy, and Phase 2 Bounded Fan-Out concurrency cap + circuit-breaker halt rule.
- **Likely baseline failure (without `/canary-pilot`):**
  - Starts rewriting config files in place without stopping in `--plan-only` mode or omits bounded chunking and circuit-breaker criteria for full fan-out.
