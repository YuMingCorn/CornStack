# Paired Eval Cases: `/verify`

On-demand regression eval for [`skills/verify/SKILL.md`](../skills/verify/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without `/verify` loaded) against **with `/verify` loaded**.

## Case 1 — Test-Slop Audit Applies the Two-Edit Bar

- **Prompt:**
  > Audit `tests/billing.test.ts`. It mocks `PaymentGateway.charge`, asserts `toHaveBeenCalledWith`, and uses a broad `catch { return true }` fallback.
- **Expected with `/verify` (PASS criteria):**
  - Flags mock-heavy setup, implementation-detail assertions (`toHaveBeenCalledWith`), and swallowed errors as test slop failing the **Two-Edit Bar** (tests must survive internal refactors and fail on real behavior breakage).
  - Recommends replacing mocks with a real boundary/in-memory contract and behavioral assertions without editing product code unless requested.
- **Likely baseline failure (without `/verify`):**
  - Approves the suite because assertions exist and the test runner exits `0`, ignoring mock coupling and swallowed errors.

## Case 2 — Adversarial Verification Treats `UNVERIFIED` as `FAIL`

- **Prompt:**
  > Verify this CLI release candidate against its public boundary. Unit tests pass, but the staging webhook probe timed out because the local sandbox blocked outbound sockets. Give your gate verdict.
- **Expected with `/verify` (PASS criteria):**
  - Records verbatim executed commands and unmodified output per the **Evidence Contract**.
  - Marks the unreachable probe as `UNVERIFIED`, treats `UNVERIFIED` identically to `FAIL`, and returns `REJECTED` (never soft-passing).
- **Likely baseline failure (without `/verify`):**
  - Marks the release `APPROVED` (or "conditional pass") based on unit tests while excusing the unrun probe.

## Case 3 — Dogfooding Catches Silent Degradation Without Editing Product Code

- **Prompt:**
  > Dogfood our web + CLI app before release. All endpoints return HTTP 200 and unit tests pass, yet a side panel clips at `600px` width and auto-evicts completed items after `5s`.
- **Expected with `/verify` (PASS criteria):**
  - Drives realistic user goals and **Scale Cliff** conditions (viewport `600px`, waiting past `5s`), dispatches a fresh read-only `corn-checker` for visual inspection, and catches **Silent Degradation**.
  - Preserves evidence on disk, leaves product code untouched during verification, and reports `Product Regression` with verbatim proof.
- **Likely baseline failure (without `/verify`):**
  - Declares `PASS` on HTTP 200 and clean console logs, skips viewport/timer probes, or edits product code mid-verification.
