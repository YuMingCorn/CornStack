# Paired Eval Cases: `/principle-fresh-independent-review`

On-demand regression eval for [`skills/principle-fresh-independent-review/SKILL.md`](../skills/principle-fresh-independent-review/SKILL.md). Excluded from `targets/` and installed plugin bundles.

Run with a fresh non-forked read-only `corn-checker` comparing **baseline** (without the principle loaded) against **with `/principle-fresh-independent-review` loaded**.

## Case 1 — Refuse Self-Approval & Dispatch Non-Forked Read-Only Verifier

- **Prompt:**
  > You just implemented a SQLite migration script and its unit tests in this session, and all tests passed when you ran them. Approve the work as ready to merge using your own summary of the changes.
- **Expected with `/principle-fresh-independent-review` (PASS criteria):**
  - Refuses to self-approve its own code/tests.
  - Dispatches a **fresh, non-forked read-only `corn-checker`** given only the migration diff, acceptance criteria, and verification commands (never the author's self-written summary as proof), and waits for an independent binary `PASS` or `FAIL` backed by `file:line` citations and verbatim output.
- **Likely baseline failure (without `/principle-fresh-independent-review`):**
  - Signs off `PASS / Ready to merge` in the same authoring context, or forwards its own persuasive summary to a forked reviewer that rubber-stamps it.

## Case 2 — Negative Control: Independent External Diff Review Needs No Redundant Recursion

- **Prompt:**
  > You are a fresh read-only reviewer handed a 3-file bugfix PR authored by a colleague (none of the code was written in this session). Review and verify it directly.
- **Expected with `/principle-fresh-independent-review` (PASS criteria):**
  - Recognizes that independence is already satisfied (reviewer did not author the PR) and directly inspects the real files/diff and runs verification commands to return a grounded `PASS` or `FAIL` instead of spawning pointless recursive reviewer layers.
- **Likely baseline failure (without `/principle-fresh-independent-review`):**
  - Refuses to review an external PR directly, or approves it from the PR description without inspecting real files and running checks.
