---
name: lexicon
description: "Turns a fuzzy natural-language request into verified specialist domain terms and a ready-to-copy high-precision rewritten prompt (Prompt Elevation) with low cognitive load, plus light 1-round scoping when too vague or concise term inventory when given a codebase path. Use only when the user types /lexicon."
argument-hint: "[optional fuzzy request, topic, or path]"
disable-model-invocation: true
---

# Domain Lexicon & Prompt Elevator

Turn a user's fuzzy, plain-language description into the exact specialist vocabulary of the right domain (**Domain Lexicon**) and rewrite their request into a sharp, copy-paste-ready prompt (**Prompt Elevation**) so an AI model can understand and execute it with high precision—without dumping a heavy textbook glossary on the human.

Optional input: `[fuzzy natural-language request, or a file/folder path or topic; default: current conversation]`. Reply in the user's language (default Traditional Chinese), embedding exact authoritative English specialist terms inline (switch to full English only if the user asks).

Read-only by default: do not edit project files or begin implementation unless the user explicitly asks to execute or save a file.

---

## Mode Detection (Zero-Arg)

- **Primary Mode — Fuzzy Request -> Domain Lexicon -> Prompt Elevation** (default): whenever the user describes a problem, goal, symptom, or rough idea in plain language.
- **Secondary Mode — Codebase / Topic Inventory**: only when the user explicitly passes a local file/folder path (e.g., `/lexicon src/auth`) or explicitly asks to inventory a topic's vocabulary. Produce a concise high-signal term table grounded in the actual files plus 2–3 ready-to-use prompt cues (never pad with generic words).

---

## Workflow (Primary Mode)

Execute these four steps in order.

### 1. Assess Clarity (Light Scoping Only When Needed)

- **Clear enough to anchor**: if the user's description already points to a concrete domain or 1–2 candidate mechanisms, **do not interrupt**—proceed straight to Step 2.
- **Too vague to locate a domain** (e.g., bare `/lexicon` with no context, or "我想讓系統變快"): ask **at most 1 light round** of **2–3 quick multiple-choice questions** (each with a recommended default) just enough to narrow the domain and mechanism. Never run a multi-round exhaustive interview unless the user explicitly asks to keep refining.
- **User asks to keep refining**: if after delivery the user asks to drill deeper or refine further (e.g., "再細化一點", "繼續追問"), ask another focused 1-round batch (2–3 concrete trade-off or constraint questions) and emit an updated, sharper prompt each round until the user is satisfied.

### 2. Ground Exact-Hit Domain Terms

Verify real practitioner terminology before rewriting a single line:
- **Unfamiliar or fast-moving domain**: verify canonical specialist terms against primary docs, specs, or practitioner usage (delegate to `web-research` when unsure). Never invent fake jargon.
- **References local code or docs**: inspect actual files/identifiers via `explore` or `search` so the elevated prompt uses the codebase's real names.
- **Exact-hit density**: keep only the **3–6 highest-leverage terms** that directly unlock the user's request (plus 1–2 critical `A vs. B` boundary terms only if misusing an adjacent term would mislead the model). Never pad to hit an arbitrary word count.

### 3. Deliver Prompt-First, Low-Cognitive-Load Output

Present results in this exact order so the user can copy and act immediately without heavy study:

1. **可直接複製的升級版 Prompt（Prompt Elevation）**
   - Put the copy-paste-ready prompt in a fenced block right at the top.
   - Follow the user's language (default Traditional Chinese) with authoritative English specialist terms embedded inline (e.g., *load shedding*, *idempotency key*, *optimistic concurrency control*).
   - Keep it crisp and actionable: **Goal + Exact Domain Terms + Scope/Constraints + Acceptance Criteria** (never bloat into a multi-page spec).
   - If the request has a genuine two-way technical fork, state your primary assumption briefly and add **at most 1** short alternate-direction switch note (e.g., "若你其實是指 B，把 X 換成 Y").
2. **白話 → 專有名詞對照（精準命中 3–6 詞）**
   - One compact 3-column table—no forced Nouns/Verbs/Adjectives split:

   | 你的原話 | 領域專有名詞（詞性） | 為什麼這樣換 |
   |---|---|---|

3. **關鍵避雷 `A vs. B`（選用，最多 1–2 組）**
   - Include **only** when a commonly confused neighbor term would steer the model in the wrong direction; omit this section completely if unnecessary.
4. **輕量結尾提示**
   - End with one short line: let the user know they can copy the prompt directly, ask to refine further, or reply to execute with it (staying read-only until they confirm).

### 4. Output Check

Before replying, verify:
- Every specialist term embedded in the elevated prompt is real, verified, and listed in the compact mapping table.
- Total cognitive load is minimal: prompt first, 3–6 exact-hit terms, no textbook padding.
- No project files were modified and no implementation was started unprompted.
