---
name: canary-pilot
description: "Preflight Canary Batch gate for high-cost, high-latency, or large-scale batch tasks (media generation, batch evals, multi-file migrations, bulk transforms): runs 2-3 representative samples with a single-page preview and mandatory human sign-off before Bounded Fan-Out. Use only when the user types /canary-pilot."
argument-hint: "[optional batch task, target list, or --plan-only]"
disable-model-invocation: true
---

# Canary Pilot (Canary Batch Preflight)

De-risk high-cost, slow, or large-scale batch operations before scaling up. Run a representative 2–3 item **Canary Batch**, deliver a single-page inspection preview with measured cost/time projections, and pause for explicit human approval before executing full **Bounded Fan-Out**.

Optional input: `[batch task, target list, or --plan-only]`. Reply in the user's language while preserving canonical technical terms and exact metrics.

| Flag | Default | Behavior |
|---|---|---|
| `--plan-only` | Off | Stops after selecting the 2–3 canary items and estimating cost/scope without running any sample yet. |

## Core Discipline

1. **Representative, not just the first three:** Pick 2–3 samples that span real variance—typically 1 median/common case, 1 complex or boundary/edge case, and (when relevant) 1 distinct format, size, or environment variant.
2. **Isolate canary outputs:** Write canary outputs to a dedicated temporary/preview location or reversible working branch so inspecting or discarding samples leaves production targets untouched.
3. **Mandatory HITL gate before scale-up:** Never proceed from the Canary Batch to full fan-out without explicit human approval of the single-page preview, projected totals, and rollback/compensation plan.
4. **Fail fast on fan-out:** During Phase 2, enforce an explicit batch/concurrency cap and a circuit breaker that halts automatically if error rate or unit cost drifts sharply above the canary baseline.

## Steps

### 1. Inventory Scope & Select Canary Batch (Read-Only)

- Enumerate the full target set (exact item count, target paths/IDs, output sink, and reversibility/rollback path).
- Select **2–3 representative canary items** and justify each pick (common case, edge/hard case, variant).
- Estimate per-item and full-batch runtime, token/API/compute cost, and failure blast radius.
- If `--plan-only` is set, stop here and present the selection table and estimates for approval.
- **Done when:** total batch size, exact 2–3 canary items with selection rationale, and isolated output path are locked.

### 2. Execute Canary Batch & Build Single-Page Preview

- Run **only** the 2–3 selected items into the isolated preview path or reversible branch.
- Record raw per-item metrics: status (`PASS`/`FAIL`), wall-clock duration, token/API cost (or resource footprint), warnings, and concrete output paths or diffs.
- Generate a **Single-Page Inspection Preview** (one concise Markdown document or self-contained offline HTML preview page) containing:
  - Side-by-side `Item | Selection Role | Input -> Output / Diff Summary | Time & Cost | Anomalies`.
  - Projected full-batch totals extrapolated from measured canary unit metrics (explicitly labeled `projected`).
  - Exact quality/drift findings (format mismatches, truncation, edge-case degradation, unexpected side effects).
- **Done when:** all 2–3 canary items have raw execution evidence and the single-page preview is ready for human inspection.

### 3. HITL Approval Gate (Stop Before Fan-Out)

- Present the single-page preview, full-batch deterministic scope, projected total cost/time, and exact rollback or compensation path.
- Ask the user to choose: **Approve full Bounded Fan-Out**, **Adjust parameters & re-run Canary Batch**, or **Abort**.
- Do not launch Phase 2 until explicit approval is received.

### 4. Bounded Fan-Out (After Explicit Approval Only)

- Execute remaining items in bounded chunks (explicit concurrency/batch cap), logging per-item status and preserving idempotency where possible.
- Trigger a **circuit breaker** and pause immediately if consecutive failures, error rate, or unit cost exceeds the agreed threshold compared to the canary baseline.
- Emit a final tally (`total`, `succeeded`, `failed`, `skipped`) backed by raw command/log evidence and exact output locations—never drop failures silently.
- **Done when:** all remaining items are accounted for with verbatim counts and any failed/skipped items are listed explicitly.

## Output Format

1. **Phase & Verdict:** `CANARY PLAN` (`--plan-only`), `AWAITING SIGN-OFF` (after Phase 2), `FAN-OUT COMPLETE`, or `HALTED (CIRCUIT BREAKER)`.
2. **Canary Preview Table:** `Item | Role (Common/Edge/Variant) | Result | Time / Cost | Output / Diff Pointer | Notes`.
3. **Full-Batch Projection & Risk Gate:** exact remaining count, projected time/cost, write scope, and rollback/compensation path.
4. **Next Action:** single clear approval question (Phase 1/3) or final verified tally with any failed/unverified items (Phase 4).
