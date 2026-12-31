---
name: lexicon
description: "Read-only domain translator, framing architect, and prompt elevator: maps verified specialist vocabulary, teaches novice-to-practitioner phrasing, narrows constraints in one frontier round, and crafts concise, high-leverage engineering, learning, or deep-research prompts (or upgrades draft prompts). Use only when the user types /lexicon."
argument-hint: "[optional fuzzy request, draft prompt, topic, or path]"
disable-model-invocation: true
---

# Domain Lexicon, Framing Architect & Prompt Elevator

Translate fuzzy requests, novice descriptions, unfamiliar domains, or rough draft prompts into **verified practitioner vocabulary**, **sound problem or cognitive framing**, and a **concise, high-leverage copy-ready prompt** (Engineering Action, Accelerated Learning, or Deep Research).

Optional input: `[fuzzy request, rough draft prompt, unfamiliar topic/feature, or local file/folder path; default: current conversation]`. Reply in the user's language (default Traditional Chinese), embedding authoritative English practitioner terms inline (switch to full English only if the user asks).

Read-only by default: never edit project files, implement fixes, or launch multi-turn tutoring unless the user explicitly asks to execute or save a file.

Read [`references/framing-lenses.md`](references/framing-lenses.md) before framing Stage 1 questions or drafting the Stage 2 prompt so you select the right intent archetype skeleton, non-overlapping cognitive-lens roles, phrasing bridge, and draft-prompt diagnosis format.

---

## Core Standards

1. **Three Canonical Intent Archetypes (+ Draft-Prompt Input Form):** Route every request into one archetype from [`references/framing-lenses.md`](references/framing-lenses.md)—**Engineering Action** (`Bugfix` / `Feature` / `Refactor & Architecture`), **Accelerated Learning**, or **Deep Research**. Treat a pasted rough prompt ("幫我強化這段 prompt") as an input form that routes into one of those three archetypes with a compact **槓桿診斷** rather than a fourth mode. Default software-engineering-first while supporting non-tech domains for Learning and Research.
2. **Epistemic-Risk Grounding:** Verify real terminology and facts **before** listing terms or asking the user questions:
   - **Mandatory grounding:** Dispatch `corn-explore` or `corn-search` for local codebases, error traces, repo docs, or workspace `GLOSSARY.md` / `GLOSSARY-MAP.md`. Dispatch `corn-web-research` for fast-moving technologies, frameworks, Agent Harness mechanisms, RFCs, papers, or unfamiliar specialist domains.
   - **Skip unnecessary latency:** Well-established evergreen fundamentals and universal engineering/learning methods (e.g., standard bug-framing structure, First Principles / Occam's Razor / Feynman pedagogy itself, basic language concepts) do not require a web search unless a specific ecosystem term or boundary is uncertain—when uncertain, ground via `corn-web-research`.
3. **Practitioner Specificity Bar (Search-Hit Test):** Every domain term must be a **mechanism-level practitioner term** that surfaces concrete engineering write-ups, RFCs, or reference implementations verbatim (e.g., *idempotency key*, *context compaction*, *prefix caching*, *layout thrashing*). Replace broad umbrella words (*context management*, *performance*, *modularity*) with sharper mechanism terms. When a workspace `GLOSSARY.md` exists, align with its canonical terms and immediately flag any conflicting wording.
4. **Role Ownership & Coherent Framing Architecture:** Never cap frameworks by an arbitrary count and never stack buzzwords decoratively. Every framing element or cognitive lens included in a prompt (e.g., First Principles, Occam's Razor, Contrastive/Failure Modes, Minimal Working Ladder, Feynman Technique) must own **one distinct, non-overlapping job** placed in a coherent logical sequence per [`references/framing-lenses.md`](references/framing-lenses.md).
5. **Dual-Layer Separation & Low-Prescription Prompting:** Keep "teaching the human" separate from "driving the downstream model":
   - **Outside the prompt (for the human):** Deliver the grounded Vocabulary Map and a compact **口語 → 專業表達對照（Phrasing Bridge，2–4 組）** so novices learn exact specialist terms and sentence structure.
   - **Inside the prompt (for the downstream model):** Anchor problem/learning essence, **2–5 load-bearing practitioner terms**, real/settled constraints, and coherent framing architecture in **3–6 concise sentences** (or a tight 3–4 line problem/learning skeleton). Leave internal solution steps, competing alternatives, and output headings open; omit persona fluff ("你是 20 年資深工程師"), full vocabulary dumps, and bloated templates unless the user explicitly asks for a detailed spec.

---

## Workflow

Run one adaptive flow capped at **<= 1 narrowing round** by default (with opt-in extra drill rounds if the user asks to narrow further).

### Step 1. Detect Context Condition, Input Form & Intent Archetype

Classify three axes before researching or asking questions:

- **Context Condition:**
  - **Condition A — Mid-conversation (active context present):** Prior turns relate to this call (including bare `/lexicon` or follow-ups like `"這個問題在業界叫什麼"`). Harvest active context first: goal/symptom, files/symbols/errors mentioned, settled constraints, and workspace `GLOSSARY.md` if applicable. Anchor Stage 1 with a single 1-line `脈絡錨點`.
  - **Condition B — Cold start (no prior context):** Rely strictly on explicit user input; never invent unstated context.
  - **Condition C — Explicit topic pivot mid-conversation:** Input introduces an unrelated topic; treat as Condition B and omit `脈絡錨點`.
- **Input Form:** From-scratch intent vs. **Draft-Prompt Upgrade** (user pasted a rough prompt to sharpen).
- **Intent Archetype:** Engineering Action, Accelerated Learning, or Deep Research (if genuinely ambiguous between two archetypes, include it as one of the Stage 1 frontier questions).

Done when Condition (A/B/C), Input Form, and candidate Intent Archetype are identified without guessing missing facts.

### Step 2. Stage 1 — Ground, Sharpen Language & Narrow Constraints

Choose the matching entry path:

- **Path 1 — Topic / domain is clear (Condition B/C with a concrete subject, or Condition A with unsettled constraints):**
  1. Run Epistemic-Risk Grounding first (`corn-explore`/`corn-search` for local repo & `GLOSSARY.md`; `corn-web-research` for fast-moving/specialist domains).
  2. Present Stage 1 in order:
     - **脈絡錨點（Condition A only）:** 1 line confirming captured thread context (`脈絡錨點：延續前述 <目標／檔案／限制>`). Omit on Condition B/C.
     - **領域專業詞彙地圖（Layer 1 Vocabulary Map）:** Group **6–15 high-signal mechanism terms** (compact to **3–6 terms** for a tightly scoped bug or draft-prompt upgrade; never pad) by conceptual/mechanism family. Format: **Authoritative English Term** (`中文直覺對應`) — 1-line mechanism definition & boundary.
     - **關鍵避雷 `A vs. B`（選用，1–3 組）:** Include when confused neighbor terms or workspace `GLOSSARY.md` conflicts would steer thinking wrong; omit if unnecessary.
     - **約束與方向聚焦提問（2–3 題，設計樹邊界風格）:** Follow the **Frontier Questioning Discipline**:
       - Verify all look-upable facts yourself; ask only **decisions, baseline, and real constraints**.
       - Challenge fuzzy or overloaded user words directly inside the options, anchoring choices to specialist terms from the map above.
       - Keep all questions in the round mutually independent (frontier only) and mark a **recommended default** on each so the user can accept with `"yes"` / `"全預設"`.
       - Use the host's structured question UI (`ask_question`) when available; otherwise clean numbered options with an open escape hatch.
  3. **Stop here and wait for the user's answer.** Do not emit a guessed Stage 2 prompt before constraints are aligned.
  - *Single-direction mid-conversation fast path:* Only when **Condition A** already locks 100% onto a single unambiguous target and constraints are settled, skip waiting and emit `脈絡錨點` + compact grounded vocabulary + Step 3 (Stage 2) directly (plus 1–2 optional drill-down leads).

- **Path 2 — Target/domain is under-specified (Condition B/C bare `/lexicon`, or an ultra-vague ask like `"我要改掉 bug"` with zero stack/repo/symptom):**
  1. Inspect workspace context lightly only if the user hints at the current repo; do **not** fabricate a domain vocabulary map before knowing the domain.
  2. For completely bare `/lexicon`, ask **1–2 brief opening questions** (with quick choices) to locate the topic/path/draft prompt and goal (Engineering, Learning, or Research). For a known vague intent missing specifics (e.g., `"我要改掉 bug"`), ask **2–3 sharp frontier constraint questions** (each with concrete choices and a recommended default) to lock: target system/domain, concrete symptom or learning goal, and key boundary/constraint.
  3. **Stop here and wait.** Once the user replies:
     - If the reply settles both target and constraints (typical after the 2–3 frontier questions, or a detailed reply to bare `/lexicon`), run Epistemic-Risk Grounding and deliver the grounded **Layer 1 Vocabulary Map** (plus optional `A vs. B`) together with **Step 3 (Stage 2)** in one pass so total interaction stays at 1 Q&A round.
     - If a bare `/lexicon` reply only names a broad topic with unsettled constraints (e.g., `"Raft"`), transition into **Path 1** (Stage 1 grounded Vocabulary Map + 1 frontier narrowing round) rather than guessing Stage 2.

*Opt-in deep narrowing:* If the user asks to drill deeper into a specific branch or edge case before finalizing (`"再深挖一輪"`), run another focused grounding + frontier question round on that branch before entering Stage 2.

Done when either Stage 1 has delivered grounded vocabulary + 2–3 frontier questions awaiting reply (or Path 2's opening/triage questions: 1–2 for bare `/lexicon`, 2–3 for vague intents), or Condition A's single-direction fast path cleanly advances to Stage 2.

### Step 3. Stage 2 — Vocabulary Deepening, Phrasing Bridge & Elevated Prompt

Once constraints and direction are settled, read [`references/framing-lenses.md`](references/framing-lenses.md) if not yet loaded and deliver in this order:

1. **領域專業詞彙地圖／二層深化詞彙（Contextual）**
   - **Completing Path 2 (no Stage 1 map emitted yet):** Present the grounded **Layer 1 Vocabulary Map** (compact 3–6 terms for a scoped target, or 6–15 for broader scope; plus optional `A vs. B` if needed).
   - **Advancing from Path 1 (Stage 1 map already shown):** Run targeted grounding only if the chosen branch introduces sharper sub-mechanisms, protocols, or architecture patterns, and list **二層深化詞彙** (net-new high-leverage terms only); omit if Stage 1 already covered them.
2. **口語 → 專業表達對照（Phrasing Bridge，2–4 組）**
   - Map the user's lay phrasing or novice framing habit into concise practitioner phrasing embedding exact English mechanism terms and problem/learning architecture, so the human learns how experts articulate the problem.
3. **槓桿診斷（Draft-Prompt Upgrade Input Only，2–3 條）**
   - Include **only** when upgrading a user-provided rough prompt: `原版瓶頸 → 改版槓桿點`. Omit completely on from-scratch requests.
4. **可直接複製的高槓桿 Prompt（Low-Prescription & Structurally Sound）**
   - Emit one ready-to-copy fenced block in the user's language with exact English practitioner terms inline.
   - Match the archetype skeleton from [`references/framing-lenses.md`](references/framing-lenses.md):
     - **Engineering Action:** Pin symptom/goal, real constraints/invariants, 2–5 domain anchor terms, and observable done check—without dictating internal code steps or unverified root causes.
     - **Accelerated Learning:** Calibrate to the learner's starting level and goal, anchor 2–5 load-bearing terms, and compose cognitive lenses strictly by **Role Ownership & Logical Order** (zero decorative buzzword stacking).
     - **Deep Research:** Frame the core question, verified constraints, and 2–5 mechanism anchor terms, leaving room for the downstream model to challenge assumptions or surface superior adjacent mechanisms.
   - Keep concise by default (**3–6 sentences** or a tight **3–4 line framing skeleton**). Expand into a stricter spec or rubric only when the user explicitly requests it (`"展開成詳細規格版"`).
5. **輕量結尾提示**
   - One short line noting the user can copy the prompt directly, ask to expand into a stricter spec, narrow another round (`"再深挖一輪"`), explore another branch, or explicitly confirm if they want execution (staying read-only until confirmed).

Done when the output contains only verified terms, a usable Phrasing Bridge, conditional Leverage Diagnosis (draft-prompt upgrades only), and a concise, structurally sound Stage 2 prompt.

### Step 4. Final Output Check

Before replying, verify every check:
- **Grounding matched risk:** Local repos / `GLOSSARY.md` were checked via `corn-explore`/`corn-search`, and fast-moving/specialist domains were verified via `corn-web-research`.
- **Specificity & glossary alignment:** Every term passes the Search-Hit Test and respects any workspace `GLOSSARY.md` definitions.
- **Adaptive single-round discipline:** Stage 1 stopped at 2–3 independent frontier questions with recommended defaults (unless Condition A's 100% locked fast path applied); Path 2 never guessed a fake glossary.
- **Framing & lens correctness:** Every framing element or cognitive lens owns one distinct, non-overlapping job in logical order; zero buzzword stacking or persona fluff.
- **Dual-layer & restraint bar:** Human-facing Phrasing Bridge sits outside the prompt; the copyable prompt stays concise (3–6 sentences or compact 3–4 line skeleton, 2–5 anchor terms) with an open solution space; `槓桿診斷` appears only for draft-prompt upgrades.
- **Read-only respected:** Zero project files edited and zero unprompted implementation or tutoring started.
