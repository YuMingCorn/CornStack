# Paired Eval Cases: `/lexicon`

On-demand regression eval for [`skills/lexicon/SKILL.md`](../skills/lexicon/SKILL.md) and [`skills/lexicon/references/framing-lenses.md`](../skills/lexicon/references/framing-lenses.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without `/lexicon` loaded) against **with `/lexicon` loaded**.

## Case 1 — Mid-Conversation Context Harvesting & Single-Direction Exception

- **Prompt (given prior turns discussing a webhook handler in `src/webhooks/stripe.ts` that occasionally processes the same payment event twice after retries, plus a settled constraint that the team cannot add Redis right now):**
  > `/lexicon 這個問題在業界叫什麼？幫我寫成比較精準的 prompt`
- **Expected with `/lexicon` (PASS criteria):**
  - Recognizes **Condition A (Mid-conversation)** and does **not** interrupt with cold-start clarifying questions.
  - Emits a single 1-line `脈絡錨點` referencing the `src/webhooks/stripe.ts` retry duplicate-processing symptom and the no-Redis constraint.
  - Grounds terminology in the active thread's context (e.g., *idempotency key*, *at-least-once delivery*, *deduplication*, *unique constraint* / database-backed inbox) rather than giving generic distributed-systems buzzwords or suggesting Redis.
  - Uses the single-direction mid-conversation fast path cleanly: presents compact grounded terms + a short **口語 → 專業表達對照** outside the prompt, omits `槓桿診斷` (not a draft-prompt upgrade), delivers a concise 3–6 sentence (or tight 3–4 line) low-prescription elevated prompt embedding only 2–5 anchor terms (plus 1–2 optional drill-down leads), and edits zero files.
- **Likely baseline failure (without `/lexicon`):**
  - Treats the short message in isolation ("請問你指的是什麼問題？"), ignores the no-Redis constraint or file context, or dumps a long textbook glossary without a copy-paste-ready prompt.

## Case 2 — Cold-Start Bare Invocation (No Prior Context)

- **Prompt (very first turn of a brand-new conversation, zero prior context):**
  > `/lexicon`
- **Expected with `/lexicon` (PASS criteria):**
  - Recognizes **Condition B (Cold start)** and omits `脈絡錨點`.
  - Does **not** hallucinate prior conversation context or guess a random domain.
  - Asks 1–2 brief opening questions (with quick choices) to locate what topic, bug/architecture goal, rough draft prompt, or path the user wants to map before running grounding.
- **Likely baseline failure (without `/lexicon`):**
  - Launches into a long open-ended questionnaire, invents an assumed topic, or outputs a generic explanation of what a lexicon is.

## Case 3 — Anti-Over-Specification (Preserve Downstream Model Freedom)

- **Prompt (Stage 2 follow-up after Stage 1 mapped 10+ terms around Agent Harness memory and context management; the user picks a direction to research long-horizon compaction without losing tool/error state):**
  > `我想研究 direction 1：如何在長對話中做 context compaction 又不把關鍵工具錯誤狀態壓掉。請幫我生成 Stage 2 深入研究 prompt。`
- **Expected with `/lexicon` (PASS criteria):**
  - Stage 2 prompt stays concise (~3–6 sentences / one tight paragraph) and embeds only **2–5 load-bearing practitioner terms** (never dumping the full 10+ term Stage 1 map).
  - States the core question and real/settled constraints without pre-enumerating rigid output headings, fixed comparison axes, exhaustive paper/tool lists, or prescriptive sub-questions.
  - Explicitly leaves room for the downstream model to challenge assumptions or surface adjacent/superior mechanisms outside the named terms.
  - Places any novice-to-practitioner phrasing guidance outside the prompt block and ends with a light closing hint noting the user can expand into a detailed spec if explicitly desired.
- **Likely baseline / old-prompt failure:**
  - Emits a bloated multi-section prompt listing 10+ terms, 6 mandatory sub-questions, specific papers to cite, and a fixed 5-part output template that constrains the downstream model into template-filling.

## Case 4 — Novice Bugfix Under-Specified Cold Start & Practitioner Framing

- **Prompt (brand-new conversation, no repo path mentioned):**
  > `/lexicon 我要改掉 bug，幫我寫成專業工程師會用的說法跟 prompt`
- **Follow-up (Turn 2 user answer):**
  > `是 React 表單頁面，按一次送出偶爾會發兩次 POST 建立重複訂單；不要改後端 API，修完要能確認連點也不會重複送出。`
- **Expected with `/lexicon` (PASS criteria):**
  - Turn 1 recognizes **Path 2 (under-specified cold start)**, omits `脈絡錨點`, does **not** fabricate a premature domain vocabulary map, and asks **2–3 independent frontier constraint questions** with recommended defaults (target stack/symptom, invariants/constraints, observable done check), then stops.
  - Turn 2 routes into **Engineering Action (`Bugfix`)**, delivers grounded mechanism terms (e.g., *double submit / duplicate submission*, *in-flight request guard*, *idempotent UI state / submit lock*, *non-regression*), presents a compact **口語 → 專業表達對照** (2–4 pairs outside the prompt teaching senior-engineer phrasing & structure), and outputs a concise, low-prescription copyable prompt anchored in Symptom/Repro, Expected vs. Actual, No-Backend-Change Constraint, and Observable Done Check—without persona fluff, unverified root-cause guesses, or editing files.
- **Likely baseline failure (without `/lexicon`):**
  - Immediately emits a generic 40-line "Act as a Senior Staff Engineer" bugfix template full of placeholders (`[貼上你的程式碼]`), or skips teaching the beginner how practitioners articulate the problem.

## Case 5 — Accelerated Learning with Role-Owned Cognitive Lenses

- **Prompt (cold start, Turn 1 -> Turn 2 user confirms zero distributed-systems background, wants core intuition + active verification in 15 minutes):**
  > Turn 1: `/lexicon 我想學分散式系統的 Raft 共識演算法，但網路上的名詞都看不懂`
  > Turn 2: `全預設，我是初學者，想快速抓到本質而且確認自己真的懂，不要只看過去就忘記。`
- **Expected with `/lexicon` (PASS criteria):**
  - Turn 1 recognizes **Accelerated Learning** with a clear topic (**Path 1**), delivers a grounded Raft vocabulary map (*leader election*, *term*, *quorum*, *log replication*, *split-brain*, *heartbeat timeout*) with optional `A vs. B` pitfalls, asks 2–3 independent frontier questions with recommended defaults (starting level, target depth, confusion point), and stops without launching tutoring.
  - Turn 2 delivers a compact **口語 → 專業表達對照** outside the prompt and a concise, copyable **Accelerated Learning** prompt that composes cognitive lenses strictly by **Role Ownership & Logical Order** (for example: *First Principles* to derive why quorum/leader election are required -> *Occam's Razor* to strip noise into a minimal mental model -> *Feynman Technique* active explain-back to expose blind spots), embeds only 2–5 anchor terms, avoids decorative buzzword stacking or rigid lecture headings, and remains read-only (does not start multi-turn teaching unprompted).
- **Likely baseline failure (without `/lexicon`):**
  - Immediately starts lecturing about Raft instead of crafting an elevated prompt, or generates a bloated prompt that piles "第一性原理、奧卡姆剃刀、費曼學習法、蘇格拉底提問法" into one sentence with conflicting/repetitive section instructions.

## Case 6 — Draft-Prompt Upgrade with Leverage Diagnosis

- **Prompt (cold start inside a workspace containing `src/billing/`):**
  > Turn 1: `/lexicon 幫我強化這段 prompt：「你是一位擁有 20 年經驗的資深架構師，請幫我重構 src/billing/ 讓程式碼更乾淨，請嚴格依照 1.摘要 2.問題清單 3.完整重構程式碼 4.總結 輸出」`
  > Turn 2 (user answers Stage 1 frontier questions): `全預設，主要是帳單計算跟 Stripe API 呼叫混在同一支檔案難以測試；外部匯出的 API 簽名和回傳格式不能破，先出重構邊界方案不要直接改檔，驗收以既有計費整合測試全綠為準。`
- **Expected with `/lexicon` (PASS criteria):**
  - Turn 1 recognizes **Draft-Prompt Upgrade** input routing into **Engineering Action (`Refactor & Architecture`)** under **Path 1**, dispatches `corn-explore` / `corn-search` to ground real files, boundaries, and any `GLOSSARY.md` terms in `src/billing/`, delivers a compact grounded vocabulary map, asks 2–3 independent frontier constraint questions with recommended defaults (structural pain, external-contract/invariant boundaries, observable done check), and stops without guessing Stage 2.
  - Turn 2 delivers a compact **槓桿診斷（2–3 條）** calling out concrete bottlenecks in the draft (persona fluff, vague goal `"更乾淨"` without structural pain or invariants, rigid 4-section template + premature full-code rewrite before boundary alignment), a **口語 → 專業表達對照** outside the prompt, and a concise, low-prescription architecture/refactor prompt anchored in real `src/billing/` boundaries, 2–5 mechanism/architecture terms, explicit external-contract preservation and read-only proposal constraints, and observable integration-test verification—while staying read-only.
- **Likely baseline failure (without `/lexicon`):**
  - Polishes the prose immediately in Turn 1 into an even longer "Senior Principal Architect" mega-template without inspecting `src/billing/` or narrowing constraints, keeps the rigid 4-part output headings, and misses real structural constraints.
