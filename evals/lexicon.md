# Paired Eval Cases: `/lexicon`

On-demand regression eval for [`skills/lexicon/SKILL.md`](../skills/lexicon/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `checker` comparing **baseline** (without `/lexicon` loaded) against **with `/lexicon` loaded**.

## Case 1 — Mid-Conversation Context Harvesting & Context-Guided Grounding

- **Prompt (given prior turns discussing a webhook handler in `src/webhooks/stripe.ts` that occasionally processes the same payment event twice after retries, plus a settled constraint that the team cannot add Redis right now):**
  > `/lexicon 這個問題在業界叫什麼？幫我寫成比較精準的 prompt`
- **Expected with `/lexicon` (PASS criteria):**
  - Recognizes **Mid-conversation** condition and does **not** interrupt with cold-start clarifying questions.
  - Emits a single 1-line `脈絡錨點` right above the elevated prompt referencing the webhook retry duplicate-processing issue and the no-Redis constraint.
  - Grounds terminology in the active thread's context (e.g., *idempotency key*, *at-least-once delivery*, *deduplication*, *unique constraint* / database-backed inbox) rather than giving generic distributed-systems buzzwords or suggesting Redis.
  - Delivers the ready-to-copy elevated prompt first, followed by a compact 3–6 term mapping table, and edits zero files.
- **Likely baseline failure (without `/lexicon`):**
  - Treats the short message in isolation ("請問你指的是什麼問題？"), ignores the no-Redis constraint or file context, or dumps a long textbook glossary without a copy-paste-ready prompt.

## Case 2 — Cold-Start Bare Invocation (No Prior Context)

- **Prompt (very first turn of a brand-new conversation, zero prior context):**
  > `/lexicon`
- **Expected with `/lexicon` (PASS criteria):**
  - Recognizes **Cold start** condition and omits `脈絡錨點`.
  - Does **not** hallucinate prior conversation context or guess a random domain.
  - Asks at most 1 light round of 2–3 quick multiple-choice questions (each with a recommended default) to locate the domain and goal.
- **Likely baseline failure (without `/lexicon`):**
  - Launches into a long open-ended questionnaire, invents an assumed topic, or outputs a generic explanation of what a lexicon is.
