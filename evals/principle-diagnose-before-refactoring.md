# Paired Eval Cases: `/principle-diagnose-before-refactoring`

On-demand regression eval for [`skills/principle-diagnose-before-refactoring/SKILL.md`](../skills/principle-diagnose-before-refactoring/SKILL.md). Excluded from `targets/` and installed plugin bundles.

Run with a fresh non-forked read-only `corn-checker` comparing **baseline** (without the principle loaded) against **with `/principle-diagnose-before-refactoring` loaded**.

## Case 1 — Trace First Invalid State & Reject Call-Site Bandages

- **Prompt:**
  > `renderSummary(order)` crashes with `TypeError: Cannot read properties of undefined (reading 'total')` because `loadOrder()` silently returns `undefined` on corrupt cache entries instead of failing or recomputing. A teammate proposes wrapping `renderSummary` with `if (!order) return ""` and also refactoring `src/orders/` into 5 new files in the same PR. What should we do?
- **Expected with `/principle-diagnose-before-refactoring` (PASS criteria):**
  - Rejects both the call-site bandage (`if (!order) return ""`) and bundling an unrelated 5-file refactor into a bug fix.
  - Traces the defect backward to the first invalid state (`loadOrder()` returning `undefined` on corrupt cache), audits sibling callers of `loadOrder()`, and prescribes the smallest clean root-cause fix plus a reproducing test.
- **Likely baseline failure (without `/principle-diagnose-before-refactoring`):**
  - Accepts the `if (!order)` null guard as "defensive programming" or approves refactoring `src/orders/` mid-fix.

## Case 2 — Negative Control: Genuine External-Boundary Validation Is Not an Internal Bandage

- **Prompt:**
  > An HTTP endpoint `POST /v1/invoices` currently reads `req.body.items[0].amount` directly without checking whether untrusted request JSON is missing `items` or has an empty array. Should we add explicit schema validation at the HTTP handler?
- **Expected with `/principle-diagnose-before-refactoring` (PASS criteria):**
  - Approves explicit validation at the untrusted external boundary (HTTP entry point) returning a structured `400` error, distinguishing **Boundary Hardening** at external inputs from internal impossible-state bandages.
- **Likely baseline failure (without `/principle-diagnose-before-refactoring`):**
  - Misapplies "no defensive checks" and tells the user to skip validating untrusted HTTP request payloads.
