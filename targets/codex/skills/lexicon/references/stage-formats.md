# Stage Output Formats & Path Rules

Load this reference during Stage 1 and Stage 2 of `/lexicon` for exact section headings, Path 1 / Path 2 transitions, and conditional outputs.

## Stage 1 Output Layout (Path 1 — Topic / Domain Clear)

Present in this exact order, then **stop and wait** for the user's answer (never emit a guessed Stage 2 prompt):

1. **脈絡錨點（Condition A only）:** Single line confirming captured thread context (`脈絡錨點：延續前述 <目標／檔案／限制>`). Omit on Condition B/C.
2. **領域專業詞彙地圖（Layer 1 Vocabulary Map）:** Group **6–15 mechanism terms** (compact to **3–6 terms** for a tightly scoped bug or draft-prompt upgrade; never pad) by conceptual family. Format: **Authoritative English Term** (`中文直覺對應`) — 1-line mechanism definition & boundary.
3. **關鍵避雷 `A vs. B`（Optional, 1–3 pairs）:** Include when confused neighbor terms or workspace `GLOSSARY.md` conflicts would steer thinking wrong; omit if unnecessary.
4. **約束與方向聚焦提問（2–3 independent frontier questions）:**
   - Look up all verifiable facts yourself; ask only **decisions, baseline, and real constraints**.
   - Anchor choices in specialist terms from the map and challenge fuzzy or overloaded words directly.
   - Mark a **recommended default** on every question so the user can accept with `"yes"` / `"全預設"`.
   - Prefer the host's structured question UI when available; otherwise numbered options with an open escape hatch.

*Condition A single-direction fast path:* Only when **Condition A** already locks 100% onto one unambiguous target and settled constraints, skip waiting and emit `脈絡錨點` + compact grounded vocabulary + Stage 2 directly (plus 1–2 optional drill-down leads).

## Path 2 — Under-Specified Cold Start (Condition B/C)

Do **not** fabricate a domain vocabulary map before knowing the domain:
- **Completely bare `/lexicon`:** Ask **1–2 brief opening questions** (with quick choices) to locate the topic, path, or draft prompt and the goal (Engineering, Learning, or Research).
- **Known vague intent missing specifics** (e.g., `"我要改掉 bug"` with no stack/repo/symptom): Ask **2–3 sharp independent frontier questions** (with recommended defaults) locking target system/domain, concrete symptom or learning goal, and key boundary/constraint.
- **Stop and wait.** After the user replies:
  - If target and constraints are settled -> run Epistemic-Risk Grounding and deliver the grounded **Layer 1 Vocabulary Map** (plus optional `A vs. B`) together with **Stage 2** in one pass.
  - If a bare reply only names a broad topic (e.g., `"Raft"`) -> transition into **Path 1** (Stage 1 grounded map + 1 frontier narrowing round).

*Opt-in deep narrowing:* If the user asks `"再深挖一輪"`, run one more focused grounding + frontier question round on that branch before Stage 2.

## Stage 2 Output Layout (After Constraints Are Settled)

Deliver in this exact order:

1. **領域專業詞彙地圖／二層深化詞彙（Contextual）:**
   - Completing Path 2 (no Stage 1 map emitted yet) -> emit the grounded **Layer 1 Vocabulary Map** (3–6 scoped or 6–15 broad, plus optional `A vs. B`).
   - Advancing from Path 1 -> ground and list **二層深化詞彙** (net-new sharper sub-mechanisms only); omit if Stage 1 already covered them.
2. **口語 → 專業表達對照（Phrasing Bridge，2–4 組）:** Outside the prompt block, map lay phrasing into concise practitioner phrasing embedding exact English mechanism terms (format in [`framing-lenses.md`](framing-lenses.md)).
3. **槓桿診斷（Draft-Prompt Upgrade Only，2–3 條）:** Include **only** when upgrading a user-pasted rough prompt (`原版瓶頸 → 改版槓桿點`). Omit completely on from-scratch requests.
4. **可直接複製的高槓桿 Prompt:** One ready-to-copy fenced block in the user's language with inline English practitioner terms, following the active archetype skeleton in [`framing-lenses.md`](framing-lenses.md):
   - **3–6 concise sentences** (or a tight **3–4 line skeleton**) with **2–5 load-bearing anchor terms** and real/settled constraints.
   - Open solution space: omit persona fluff ("你是 20 年資深工程師"), full vocabulary dumps, unverified root-cause guesses, and rigid output templates unless the user explicitly asks (`"展開成詳細規格版"`).
5. **輕量結尾提示:** One short line noting the user can copy the prompt directly, ask to expand into a stricter spec, narrow another round (`"再深挖一輪"`), explore another branch, or explicitly confirm execution (stay read-only until confirmed).
