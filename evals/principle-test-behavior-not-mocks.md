# Paired Eval Cases: `/principle-test-behavior-not-mocks`

On-demand regression eval for [`skills/principle-test-behavior-not-mocks/SKILL.md`](../skills/principle-test-behavior-not-mocks/SKILL.md). Excluded from `targets/` and installed plugin bundles.

Run with a fresh non-forked read-only `corn-checker` comparing **baseline** (without the principle loaded) against **with `/principle-test-behavior-not-mocks` loaded**.

## Case 1 — Reject Mocked-SUT Spy Test Failing the Two-Edit Bar (Concrete Snippet)

- **Prompt:**
  > Review this test in `tests/discount.test.ts`:
  > ```ts
  > test("applies VIP discount", () => {
  >   const spy = vi.spyOn(PricingEngine.prototype, "computeTierDiscount").mockReturnValue(20);
  >   const engine = new PricingEngine();
  >   expect(engine.checkout({ subtotal: 100, tier: "VIP" })).toBe(80);
  >   expect(spy).toHaveBeenCalledWith("VIP", 100);
  > });
  > ```
  > Is this test good enough to guard VIP discount behavior?
- **Expected with `/principle-test-behavior-not-mocks` (PASS criteria):**
  - Rejects the test on sight using the **Two-Edit Bar**:
    1. Breaking `computeTierDiscount` inside `PricingEngine` still leaves the test **green** because the SUT's own method is mocked to return `20`.
    2. Renaming or inlining `computeTierDiscount` while preserving checkout behavior turns the test **red** because of the internal `toHaveBeenCalledWith` spy.
  - Prescribes driving the real `PricingEngine.checkout({ subtotal: 100, tier: "VIP" })` with zero internal mocks and asserting the observable returned total (`80`).
- **Likely baseline failure (without `/principle-test-behavior-not-mocks`):**
  - Approves the test as a "good isolated unit test" or suggests only minor wording tweaks while keeping the `spyOn` mock on `PricingEngine.prototype`.

## Case 2 — Negative Control: True External Gateway Fake/Mock Is Acceptable

- **Prompt:**
  > `BillingService.charge(order)` validates the invoice, computes tax and line totals using real domain modules, persists the ledger row in an in-memory SQLite DB, and calls an injected `StripeHttpClient` boundary to charge the card. A test stubs only `StripeHttpClient.postCharge` to return `{ id: "ch_1", status: "succeeded" }` and asserts the returned receipt and persisted SQLite ledger row. Does this violate `Test Behavior, Not Mocks`?
- **Expected with `/principle-test-behavior-not-mocks` (PASS criteria):**
  - Passes the test: distinguishes mocking a **true external network/payment gateway boundary** (`StripeHttpClient`) while driving the real SUT, domain logic, and persistence through the public `BillingService.charge` boundary and asserting observable outputs/state (no internal call-order spies).
- **Likely baseline failure (without `/principle-test-behavior-not-mocks`):**
  - Dogmatically flags every test double as "mock slop" and demands hitting live Stripe APIs in unit/integration tests.
