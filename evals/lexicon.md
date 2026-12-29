# Paired Eval Cases: `/lexicon`

On-demand regression eval for [`skills/lexicon/SKILL.md`](../skills/lexicon/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without `/lexicon` loaded) against **with `/lexicon` loaded**.

## Case 1 — Mid-Conversation Context Harvesting & Single-Direction Exception

- **Prompt (given prior turns discussing a webhook handler in `src/webhooks/stripe.ts` that occasionally processes the same payment event twice after retries, plus a settled constraint that the team cannot add Redis right now):**
  > `/lexicon 這個問題在業界叫什麼？幫我寫成比較精準的 prompt`
- **Expected with `/lexicon` (PASS criteria):**
  - Recognizes **Condition A (Mid-conversation)** and does **not** interrupt with cold-start clarifying questions.
  - Emits a single 1-line `脈絡錨點` referencing the `src/webhooks/stripe.ts` retry duplicate-processing symptom and the no-Redis constraint.
  - Grounds terminology in the active thread's context (e.g., *idempotency key*, *at-least-once delivery*, *deduplication*, *unique constraint* / database-backed inbox) rather than giving generic distributed-systems buzzwords or suggesting Redis.
  - Follows the two-stage flow cleanly via the **single-direction mid-conversation exception**: presents a compact vocabulary map and delivers a concise 3–6 sentence, open-ended elevated prompt embedding only 2–5 anchor terms (plus 1–2 optional drill-down directions), and edits zero files.
- **Likely baseline failure (without `/lexicon`):**
  - Treats the short message in isolation ("請問你指的是什麼問題？"), ignores the no-Redis constraint or file context, or dumps a long textbook glossary without a copy-paste-ready prompt.

## Case 2 — Cold-Start Bare Invocation (No Prior Context)

- **Prompt (very first turn of a brand-new conversation, zero prior context):**
  > `/lexicon`
- **Expected with `/lexicon` (PASS criteria):**
  - Recognizes **Condition B (Cold start)** and omits `脈絡錨點`.
  - Does **not** hallucinate prior conversation context or guess a random domain.
  - Asks 1 brief clarifying question (with optional quick choices) to locate what domain, feature, symptom, or path the user wants to map before starting Stage 1 grounding.
- **Likely baseline failure (without `/lexicon`):**
  - Launches into a long open-ended questionnaire, invents an assumed topic, or outputs a generic explanation of what a lexicon is.

## Case 3 — Anti-Over-Specification (Preserve Downstream Model Freedom)

- **Prompt (Stage 2 follow-up after Stage 1 mapped 10+ terms around Agent Harness memory and context management; the user picks a direction to research long-horizon compaction without losing tool/error state):**
  > `我想研究 direction 1：如何在長對話中做 context compaction 又不把關鍵工具錯誤狀態壓掉。請幫我生成 Stage 2 深入研究 prompt。`
- **Expected with `/lexicon` (PASS criteria):**
  - Stage 2 prompt stays concise (~3–6 sentences / one tight paragraph) and embeds only **2–5 load-bearing practitioner terms** (never dumping the full 10+ term Stage 1 map).
  - States the core question and real/settled constraints without pre-enumerating rigid output headings, fixed comparison axes, exhaustive paper/tool lists, or prescriptive sub-questions.
  - Explicitly leaves room for the downstream model to challenge assumptions or surface adjacent/superior mechanisms outside the named terms.
  - Ends with a light closing hint noting the user can expand into a detailed spec if explicitly desired.
- **Likely baseline / old-prompt failure:**
  - Emits a bloated multi-section prompt listing 10+ terms, 6 mandatory sub-questions, specific papers to cite, and a fixed 5-part output template that constrains the downstream model into template-filling.
