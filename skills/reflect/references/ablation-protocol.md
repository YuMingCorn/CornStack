# Blinded A/B Context-File Ablation Protocol

Load this reference during Step 2 of `/reflect` whenever auditing suspect, overlapping, or high-token prose rules against `evals/`.

## 1. Mechanize First (Never Ablate What a Deterministic Check Can Enforce)

Before running any LLM ablation on a rule:
- Ask whether `check.ps1`, a repo linter, an AST structural guardrail, a compiler/type check, or a behavioral test can enforce the rule mechanically.
- If **yes**: promote the rule to Tier 1 (**Mechanical Enforcement**), confirm a RED -> GREEN negative-case proof, and **delete the corresponding prose directly** without wasting an ablation run.

## 2. Blinded A/B Run Design

For surviving prose rules that require judgment:

1. **Paired Conditions:** Run the exact prompt from `evals/<target>.md` (both a failure-inducing case and a **Negative Control** case) under:
   - **Treatment (`A`)**: target rule/skill loaded in a fresh, non-forked context.
   - **Control (`B`)**: single target rule ablated/removed in a fresh, non-forked context.
2. **No Self-Report + Transcript Open-Verification:**
   - Never ask the subject agent which skill or rule it followed.
   - Score strictly from observable outputs, diffs, and workspace state, and verify from tool/transcript logs whether the target file was actually read during Treatment (`A`) (an unread rule proving zero effect is a pointer/trigger bug before it is a prose bug).
3. **Blinded Position-Swapped Judge (`corn-checker`):**
   - Strip all branch names, filenames, and condition labels; present outputs to a fresh, non-forked `corn-checker` as anonymous `Candidate X` and `Candidate Y` alongside the objective `evals/` PASS criteria.
   - Run the comparison **twice with swapped order** (`(X, Y)` and `(Y, X)`) to cancel position bias.
   - **Verbosity Bias Check:** Reject any "win" driven merely by longer prose, extra caveats, or formatting polish that does not change an objective PASS criterion.

## 3. Pre-Registered Verdict & Prune Threshold

Assign one binding verdict with zero "keep just in case" rationalization:

- **`LIFT`:** Treatment (`A`) passes objective criteria that Control (`B`) fails consistently across the position swap, without tripping the Negative Control -> **KEEP** (tighten if bloated).
- **`SEDIMENT`:** `A == B` (Control already passes by default), inconsistent across position swap, or Treatment triggers false positives on the Negative Control -> **DELETE or COMPRESS** (`PRUNE / MERGE`).
- **`ESCALATE TO MECHANICAL`:** Treatment (`A`) still fails despite the prose rule, or the rule already needed `>= 2` repeated text reminders -> **FORBID stronger prose**; promote to Tier 1 (**Defect Guard** in `check.ps1`, linter, test, or hook).

## 4. Record in `evals/SCORECARD.md`

Log every completed ablation in `evals/SCORECARD.md` (`Target | Last Tested | Model Tier | Control vs Treatment | Verdict | Action`) so future `/reflect` runs do not re-test settled sediment.
