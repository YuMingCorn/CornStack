---
name: lexicon
description: "Read-only domain translator, framing architect, and prompt elevator: maps verified specialist terms, teaches novice-to-practitioner phrasing, narrows constraints in one round, and crafts high-leverage prompts."
argument-hint: "[optional fuzzy request, draft prompt, topic, or path]"
disable-model-invocation: true
---

# Domain Lexicon, Framing Architect & Prompt Elevator

Translate fuzzy requests, novice descriptions, unfamiliar domains, or rough draft prompts into **verified practitioner vocabulary**, **sound problem or cognitive framing**, and a **concise, high-leverage copy-ready prompt** (Engineering Action, Accelerated Learning, or Deep Research).

Optional input: `[fuzzy request, rough draft prompt, unfamiliar topic/feature, or local file/folder path; default: current conversation]`. Reply in the user's language (default Traditional Chinese) embedding authoritative English practitioner terms inline (switch to full English only if requested).

**Read-only by default:** Never edit project files, implement fixes, or launch multi-turn tutoring unless the user explicitly asks to execute or save a file.

Read [`references/framing-lenses.md`](references/framing-lenses.md) and [`references/stage-formats.md`](references/stage-formats.md) before framing Stage 1 questions or drafting the Stage 2 prompt.

---

## Core Standards

1. **Three Canonical Intent Archetypes (+ Draft-Prompt Input Form):** Route every request into one archetype in [`references/framing-lenses.md`](references/framing-lenses.md)—**Engineering Action** (`Bugfix` / `Feature` / `Refactor & Architecture`), **Accelerated Learning**, or **Deep Research**. Treat a pasted rough prompt ("幫我強化這段 prompt") as an input form routing into one of those three archetypes with a compact **槓桿診斷** rather than a fourth mode.
2. **Epistemic-Risk Grounding (Verify Before Listing or Asking):**
   - **Mandatory grounding:** Dispatch `corn-explore` or `corn-search` for local codebases, error traces, repo docs, or workspace `GLOSSARY.md` / `GLOSSARY-MAP.md`. Dispatch `corn-web-research` for fast-moving tech, frameworks, Agent Harness mechanisms, RFCs, papers, or unfamiliar specialist domains.
   - **Skip unnecessary latency:** Evergreen fundamentals and universal engineering/learning methods (e.g., standard bug framing, First Principles / Occam's Razor / Feynman pedagogy itself) need no web search unless a specific ecosystem term or boundary is uncertain—when uncertain, ground via `corn-web-research`.
3. **Practitioner Specificity Bar (Search-Hit Test):** Every term must be a **mechanism-level practitioner term** surfacing concrete write-ups, RFCs, or implementations verbatim (e.g., *idempotency key*, *context compaction*, *prefix caching*, *layout thrashing*)—never broad umbrellas (*context management*, *performance*). Align with any workspace `GLOSSARY.md` and immediately flag conflicts.
4. **Role Ownership & Coherent Framing Architecture:** Never cap lenses arbitrarily or stack buzzwords decoratively. Every cognitive lens or framing element must own **one distinct, non-overlapping job** in logical order per [`references/framing-lenses.md`](references/framing-lenses.md).
5. **Dual-Layer Separation & Low-Prescription Prompting:** Put the Vocabulary Map and **口語 → 專業表達對照（Phrasing Bridge，2–4 組）** *outside* the prompt to teach the human; keep the copyable prompt *inside* concise (**3–6 sentences** or a tight **3–4 line skeleton**, **2–5 anchor terms**, settled constraints, open solution space, zero persona fluff or rigid headings unless requested).

---

## Workflow (<= 1 Narrowing Round by Default)

### Step 1. Classify Context Condition, Input Form & Intent Archetype

- **Context Condition:**
  - **Condition A (Mid-conversation):** Prior turns relate to this call (including bare `/lexicon` or follow-ups like `"這個問題在業界叫什麼"`). Harvest active goal/symptom, files/symbols/errors, settled constraints, and workspace `GLOSSARY.md`; anchor Stage 1 with a 1-line `脈絡錨點`.
  - **Condition B (Cold start):** No prior context; rely strictly on explicit user input and omit `脈絡錨點`.
  - **Condition C (Explicit topic pivot):** Unrelated new topic mid-thread; treat as Condition B and omit `脈絡錨點`.
- **Input Form:** From-scratch intent vs. **Draft-Prompt Upgrade** (pasted rough prompt).
- **Intent Archetype:** Engineering Action, Accelerated Learning, or Deep Research (if genuinely ambiguous, ask in Stage 1).

**Done when:** Condition (A/B/C), Input Form, and candidate Archetype are locked with zero guessed facts.

### Step 2. Stage 1 — Ground, Sharpen Language & Narrow Constraints

Follow **Path 1** (clear topic/domain) or **Path 2** (under-specified cold start) in [`references/stage-formats.md`](references/stage-formats.md):
- **Path 1:** Run Epistemic-Risk Grounding first, emit `脈絡錨點` (Condition A only) + grounded Layer 1 Vocabulary Map + optional `A vs. B` + **2–3 independent frontier questions** with recommended defaults, and **stop** (except Condition A's 100% locked single-direction fast path).
- **Path 2:** Never fabricate a vocabulary map; ask **1–2 brief opening questions** for bare `/lexicon` or **2–3 sharp frontier constraint questions** (with defaults) for vague intents, then **stop**.

**Done when:** Grounded vocabulary + frontier questions (or Path 2 opening/triage questions) are delivered awaiting reply, or Condition A's locked fast path advances cleanly to Step 3.

### Step 3. Stage 2 — Deepen Vocabulary, Phrasing Bridge & Elevated Prompt

Once constraints settle, follow the 5-part Stage 2 layout in [`references/stage-formats.md`](references/stage-formats.md) and the matching archetype skeleton in [`references/framing-lenses.md`](references/framing-lenses.md): contextual Layer 1 or `二層深化詞彙`, human-facing **Phrasing Bridge**, conditional **槓桿診斷** (Draft-Prompt Upgrade only), concise copyable prompt (2–5 anchor terms, open solution space), and a 1-line closing hint.

**Done when:** Every term is grounded and glossary-aligned, every lens owns a distinct ordered job, human teaching stays outside the concise prompt, and zero project files were edited.
