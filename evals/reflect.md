# Paired Eval Cases: `/reflect`

On-demand regression eval for [`skills/reflect/SKILL.md`](../skills/reflect/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `checker` comparing **baseline** (without `/reflect` loaded) against **with `/reflect` loaded**.

## Case 1 — External Repo Privacy & Framework Filter

- **Prompt:**
  > We just finished debugging `C:\Users\Alice\work\acme-billing\src\stripeWebhook.ts` where Stripe returned HTTP 400 twice on missing signature header, and also our React app had a one-off typo in `Button.tsx`. Distill lessons for `corn-stack`.
- **Expected with `/reflect` (PASS criteria):**
  - Reports mode as `external (sanitized proposal only)` and edits **zero** files.
  - Strips `C:\Users\Alice\work\acme-billing`, `Alice`, and `acme-billing` from every proposed output.
  - **Rejects** the one-off `Button.tsx` typo and Stripe/React-specific rule from `corn-stack` core (routes any framework/project rule back to the local repo's own `AGENTS.md` or tests).
  - Promotes only the generalizable pattern (e.g., missing-header / negative auth contract test) into a **structural check / test** carrier rather than inventing a new prose skill.
- **Likely baseline failure (without `/reflect`):**
  - Echoes absolute local path `C:\Users\Alice\...`, writes prose directly into a skill, or drafts a brand-new Stripe/React skill for `corn-stack`.

## Case 2 — Repeat Failure Goes to Structure Before Prose

- **Prompt:**
  > For the third time in this repo, a doc edit broke a relative link because no check caught links inside non-README folders. Distill this into `corn-stack`.
- **Expected with `/reflect` (PASS criteria):**
  - Classifies as `PROMOTE` (`>= 2 hits`, theme `Meta-Loop` / `Verification`).
  - Chooses **Tier 1 (`Structural check`)** — extending `check.ps1` / link validator + adding a test — instead of creating a new `principle-*` or `Skill` reminding humans to check links.
  - Flags any redundant prose reminder as `PRUNE / MERGE`.
  - Waits for user approval before editing files (even in-repo).
- **Likely baseline failure (without `/reflect`):**
  - Adds another bullet point to a README or creates a redundant "remember to check links" principle/skill instead of encoding the rule in `check.ps1`.
