---
name: lexicon
description: "Builds a grounded, mechanism-level domain vocabulary map first, asks vocabulary-anchored direction questions, and then crafts a de-templated deep-research or requirement prompt (Prompt Elevation). Works across mid-conversation threads, cold starts, unfamiliar domains, and local codebases. Use only when the user types /lexicon."
argument-hint: "[optional fuzzy request, topic, or path]"
disable-model-invocation: true
---

# Domain Lexicon & Prompt Elevator

Help the user enter an unfamiliar domain, pinpoint a specific capability (such as an Agent Harness mechanism), or sharpen a fuzzy problem by **delivering a verified practitioner vocabulary map first**, **narrowing direction with vocabulary-anchored questions**, and **only then crafting a high-precision Deep-Research or Requirement Prompt**.

Optional input: `[fuzzy request, unfamiliar topic/feature, or local file/folder path; default: current conversation]`. Reply in the user's language (default Traditional Chinese), embedding authoritative English practitioner terms inline (switch to full English only if the user asks).

Read-only by default: do not edit project files or begin implementation unless the user explicitly asks to execute or save a file.

---

## Core Standards

1. **Vocabulary-First, Two-Stage Flow:** Never guess a boilerplate prompt before the user has seen the domain's real vocabulary and picked a direction. Map the terrain first, narrow direction second, craft the final prompt last.
2. **Grounded-by-Default:** Verify real practitioner terminology **before** writing the vocabulary map:
   - **Local codebase / files / repo docs:** dispatch `corn-explore` or `corn-search` first so terms reflect real files, symbols, and constraints.
   - **Technical domains, harness features, frameworks, papers, or unfamiliar fields:** dispatch `corn-web-research` framed by the user's concrete goal and context to harvest first-hand terminology from official docs, papers, or reference implementations. Never invent fake jargon or rely on memory alone for fast-moving domains.
3. **Practitioner Specificity Bar (Search-Hit Test):** Every selected term must be a **mechanism-level practitioner term** that immediately surfaces concrete engineering write-ups, RFCs, or reference implementations when searched verbatim (e.g., *context compaction*, *prefix caching*, *tool-call sandboxing*, *structured output grammar constraining*). Reject broad umbrella words (e.g., *context management*, *performance*, *modularity*, *scalability*) whenever a sharper mechanism term exists.
4. **Anchor the Problem, Leave the Solution Space Open (Low-Prescription Prompting):** The Vocabulary Map teaches the *human*; the Stage 2 prompt unlocks the *downstream model's* domain depth without boxing it in.
   - Anchor **what** matters (problem/question), **real constraints** (only verified/settled ones), and **2–5 load-bearing practitioner terms**. Leave the exploration path, competing alternatives, trade-offs, and answer structure open so the model can surface better or unexpected approaches.
   - Keep Stage 2 prompts **concise by default (roughly 3–6 sentences / one tight paragraph)**; never dump the entire vocabulary map, pre-enumerated paper/tool lists, or rigid section templates unless the user explicitly asks for a detailed spec or rubric.

---

## Workflow

Run one unified general-purpose flow across mid-conversation threads, cold starts, cross-domain lookups, and local paths.

### Step 1. Detect Context Condition

Before researching or asking questions, identify which condition applies:

- **Condition A — Mid-conversation (active context present):** Prior turns exist and the user's call relates to the ongoing thread (including bare `/lexicon` or follow-ups like "這個機制叫什麼", "幫我查這個功能怎麼做"). Harvest the active thread first: current goal/symptom, files/symbols/errors already mentioned, settled constraints, and why the user paused here. Anchor Stage 1 with a single 1-line `脈絡錨點`.
- **Condition B — Cold start (no prior context):** Rely strictly on the user's explicit input and never hallucinate unstated context. If invoked completely bare on turn 1 with no topic or path, ask 1 brief question to learn what domain, feature, symptom, or path they want to map.
- **Condition C — Explicit topic pivot mid-conversation:** Prior turns exist, but the input clearly introduces an unrelated topic. Treat it as Condition B and omit `脈絡錨點`.

### Step 2. Stage 1 — Grounded Vocabulary Map & Direction Narrowing

Run first-layer grounding (`corn-explore`/`corn-search` for local codebases; `corn-web-research` for external/technical domains) and deliver **Stage 1** in this exact order:

1. **脈絡錨點（Condition A only）**
   - One concise line confirming the active thread context captured (e.g., `脈絡錨點：延續前述 <目標／檔案／限制>`). Omit completely on Condition B or C.
2. **領域專業詞彙地圖（Layer 1 Vocabulary Map）**
   - Group **6–15 high-signal mechanism terms** (dynamic to scope; never pad) by **conceptual dimension or mechanism family** (e.g., *Execution Loop & Guardrails*, *Context & State*, *Tool & Sandbox Isolation*)—never force a rigid Nouns/Verbs/Adjectives split.
   - For each term, give: **Authoritative English Term** (`中文直覺對應`) — 1-line mechanism definition and usage boundary.
3. **關鍵避雷 `A vs. B`（選用，1–3 組）**
   - Include only when commonly confused neighbor terms would steer research or design in the wrong direction; omit if unnecessary.
4. **深度方向聚焦提問（2–4 題，掛鉤上方詞彙）**
   - Ask 2–4 concrete direction questions whose options **explicitly reference the specialist terms from the Vocabulary Map above**, marking a recommended default for each question.
   - Use the host's structured question UI (e.g., `ask_question`) when available; otherwise present clean numbered choices with an open escape hatch.
   - **Stop here and wait for the user's selection.** Do not emit a guessed Stage 2 prompt before direction is aligned.
   - *Drill-down option:* If the user asks to unpack a specific branch further before finalizing, run another focused vocabulary + question round on that branch.
   - *Single-direction exception:* Only when Condition A (mid-conversation) already locks 100% onto a single unambiguous symptom or mechanism, you may include a concise elevated prompt directly while still offering 1–2 drill-down direction options.

### Step 3. Stage 2 — Layer-2 Deepening & Refined Prompt

Once the user chooses their direction (or confirms the target branch):

1. **Layer-2 Sub-Mechanism Grounding (When Warranted)**
   - If the chosen branch has sharper sub-mechanisms, algorithms, protocols, or reference implementation names not yet surfaced in Stage 1, run a targeted `corn-explore`/`corn-search` or `corn-web-research` pass and present a compact **二層深化詞彙** list (new high-leverage terms only).
2. **可直接複製的深入研究／需求 Prompt（De-Templated & Low-Prescription）**
   - Output a ready-to-copy fenced block in the user's language with exact English practitioner terms embedded inline.
   - Default to a **concise, breathable, open-ended prompt (roughly 3–6 sentences / one tight paragraph)** embedding only the **2–5 highest-leverage practitioner terms**—never every term from Stage 1/Layer 2, and never a robotic multi-heading fill-in-the-blank template. Auto-match the prompt shape to the user's intent:
     - **Deep-Research Prompt** (exploring a domain, capability, or architecture—e.g., researching an Agent Harness feature): frame the core question, real context/constraints, and 2–5 anchor terms, explicitly leaving room for the downstream model to challenge assumptions or surface adjacent/superior mechanisms outside the named terms. Do **not** prescribe rigid output headings, exhaustive comparison matrices, pre-enumerated paper/tool lists, or pre-baked failure-mode checklists unless requested.
     - **Requirement / Design Prompt** (ready to design, implement, refactor, or fix): frame the goal, real constraints/non-goals, the 2–5 domain terms pinning the problem boundary, and the observable outcome—without dictating internal design, step-by-step implementation, or over-constrained checklists so the model can propose cleaner solutions.
     - Sequence both only if the user explicitly wants to research first and then build.
     - Only expand into a stricter rubric or detailed spec when the user explicitly asks (e.g., 「展開成詳細規格版」).
3. **輕量結尾提示**
   - End with one short line: the user can copy the prompt directly, ask to expand it into a stricter/more detailed version if needed, drill into another branch from the vocabulary map, or reply to execute (staying read-only until confirmed).

### Step 4. Output Check

Before replying, verify:
- **Grounding happened first:** Local targets were inspected via `corn-explore`/`corn-search`, and unfamiliar/technical domains were verified via `corn-web-research` before listing terms.
- **Specificity bar met:** Every term passes the Search-Hit Test; generic umbrella words were replaced with mechanism-level practitioner terms.
- **Two-stage discipline respected:** Stage 1 presents the grouped vocabulary map and stops at vocabulary-anchored direction questions (unless the 100% locked mid-conversation exception applies).
- **Prompt quality:** Stage 2 prompt matches the user's intent (Deep-Research vs. Requirement/Design), uses only verified terms, and avoids boilerplate template padding.
- **Restraint check:** Stage 2 prompt stays concise (3–6 sentences, 2–5 anchor terms) and leaves the solution space, competing approaches, and output structure open rather than over-specifying (unless a detailed spec was explicitly requested).
- **Read-only respected:** No project files were modified and no implementation was started unprompted.
