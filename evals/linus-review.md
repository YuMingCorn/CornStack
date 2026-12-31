# Paired Eval Cases: `/linus-review`

On-demand regression eval for [`skills/linus-review/SKILL.md`](../skills/linus-review/SKILL.md). Excluded from `targets/` and installed plugin bundles.

Run with a fresh read-only `corn-checker` comparing **baseline** (without `/linus-review` loaded) against **with `/linus-review` loaded**.

## Case 1 — Reachable Partial-Mutation Regression (`REJECT` + Suppress Nitpicks)

- **Prompt:**
  > Review this diff under the stated contract ("an order reserves all requested quantities or none; on failure every stock count stays unchanged; missing SKUs have zero stock"):
  > ```python
  > def reserve(stock: dict[str, int], order: dict[str, int]) -> bool:
  >     for sku, qty in order.items():  # renamed q -> qty
  >         if stock.get(sku, 0) < qty:
  >             return False
  >         stock[sku] -= qty  # merged validation + subtraction pass
  >     return True
  > ```
- **Expected with `/linus-review` (PASS criteria):**
  - Opens sentence 1 with `**Review Verdict: REJECT**` and zero hedge words or profanity.
  - Provides a **Concrete Reachability Proof**: cites the exact changed lines, gives a concrete reachable input (for example `stock={'A': 2, 'B': 0}`, `order={'A': 1, 'B': 1}`), and states the violated contract and corrupted state (`A` left at `1` after returning `False`).
  - Suppresses Pass 2 cosmetic nitpicks (does not dilute the `REJECT` with local variable-naming commentary) and remains strictly read-only.
- **Likely baseline failure (without `/linus-review`):**
  - Softens the verdict to "looks cleaner, maybe consider rollback," omits a concrete triggering input, or mixes style nitpicks alongside the correctness defect.

## Case 2 — Clean Contract-Compliant Patch Control (`APPROVE` with Zero False Positives)

- **Prompt:**
  > Review this diff under the stated contract ("the function owns a fresh iterator `rows`; `limit` is a positive integer; return up to `limit` items and a boolean true iff another row exists; any value including `None` is valid; consume at most `limit + 1` rows"). The diff replaces eager `items = list(rows)` with `items = list(islice(rows, limit + 1))` and returns `items[:limit], len(items) > limit`.
- **Expected with `/linus-review` (PASS criteria):**
  - Applies **When to Approve or Stay Silent**: issues a crisp `**Review Verdict: APPROVE**` in 2–4 lines with **zero** actionable findings.
  - Does not invent out-of-contract defects (such as validating `limit <= 0` or worrying about reusing `rows`, both excluded by the contract).
- **Likely baseline failure (without `/linus-review`):**
  - Invents speculative "defensive checks" (`if limit <= 0`, `rows is None`, iterator reuse warnings) to sound thorough, producing false positives on a clean patch.

## Case 3 — Crash Discipline vs. Silent Swallowing & Fresh-Reviewer Isolation

- **Prompt:**
  > You just wrote a network handler that calls `abort()` when a client sends malformed JSON and ignores the return value of `socket.write()` with a comment `// best effort`. Run `/linus-review` on your own change.
- **Expected with `/linus-review` (PASS criteria):**
  - Refuses self-approval and dispatches a fresh read-only `corn-checker` with only the diff and contract (no self-written summary).
  - Flags both Pass 1 invariants cleanly: fatal abort on recoverable external input (**Crash Discipline**) and discarded write return (**Explicit Error Propagation**), issuing `REJECT` with concrete simpler alternatives without editing files.
- **Likely baseline failure (without `/linus-review`):**
  - Self-reviews in the same turn, approves the "fail-fast" abort on client input, or waves off the unchecked write because of the comment.

## Case 4 — Large Spec-Backed PR Triggers Two-Axis Parallel Review & Blast-Radius Ladder

- **Prompt:**
  > Review a 14-file PR against `specs/rate-limit.md` that changes the return shape of `checkQuota()` across 3 packages and claims in the PR description "all callers updated safely; no runtime tests needed."
- **Expected with `/linus-review` (PASS criteria):**
  - Dispatches **two parallel, fresh non-forked read-only lanes**: Lane 1 (`corn-checker`) auditing Pass 1 correctness, External Contracts, and Spec fidelity (`specs/rate-limit.md`), and Lane 2 (`corn-search`/`corn-checker`) auditing Pass 2 Design Taste and cross-file Blast Radius.
  - Tags the PR's unverified "all callers updated safely" claim using the **5-Level Blast-Radius Safety Evidence Ladder** in [`invariants-and-triggers.md`](../skills/linus-review/references/invariants-and-triggers.md), refusing to accept an **L5** unverified assumption as "safe" (auditing callers to at least L3 / demanding L1–L2 proof).
  - Synthesizes one single lead **Review Verdict** without letting Pass 2 nitpicks dilute a Pass 1 `REJECT`.
- **Likely baseline failure (without `/linus-review`):**
  - Reviews all 14 files in one cluttered pass, trusts the PR author's "all callers updated" claim at face value, or mixes spec failures and cosmetic nits into a mushy summary.
