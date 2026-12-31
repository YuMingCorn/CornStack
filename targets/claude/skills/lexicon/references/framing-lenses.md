# Framing Architectures & Cognitive Lenses Reference

Consult this reference when classifying user intent, designing Stage 1 constraint questions, choosing cognitive lenses, or shaping the Stage 2 elevated prompt and **Phrasing Bridge**.

---

## 1. Three Canonical Intent Archetypes

Route every request—whether from scratch or upgrading an existing rough prompt—into the single archetype that matches the user's real goal. Sequence two archetypes only when the user explicitly asks to research/learn first and then build.

### Archetype A — Engineering Action (`Bugfix` / `Feature` / `Refactor & Architecture`)

Use when the user wants to fix a bug, add a capability, refactor a module, or design/evaluate software architecture.

- **Framing Architecture (problem-side skeleton):**
  - **Bugfix:** `Symptom & Minimal Repro` -> `Expected vs. Actual` -> `Scope / Invariants` -> `Observable Done Check` (leave root-cause theories unassumed unless verified).
  - **Feature / Change:** `Goal & Caller Contract` -> `Real Constraints / Non-Goals` -> `Domain Anchor Terms (2–5)` -> `Observable Verification Check`.
  - **Refactor & System Architecture:** `Current Structural Pain & Context` -> `Data / Ownership & Failure Boundaries` -> `Hard Constraints / Non-Goals` -> `Trade-off Evaluation Criteria`.
- **High-leverage Stage 1 constraint questions (pick the unsettled 2–3):**
  - What is the concrete target (module/path/stack) and observable symptom vs. expected behavior?
  - What invariants, external contracts, or operational constraints must NOT break (e.g., no new infra, backward-compatible API, read-only diagnosis first)?
  - What observable check defines "done" (repro test turning green, benchmark delta, architecture trade-off options before editing)?
- **What to keep open in the Stage 2 prompt:** Internal implementation steps, unverified root-cause guesses, and rigid file-by-file instructions—pin the problem boundary and let the downstream model propose the cleanest root-cause fix or architecture.

### Archetype B — Accelerated Learning (Mental-Model Construction)

Use when the user wants to understand a concept, mechanism, system, or non-technical domain quickly and deeply without passive encyclopedia dumps.

- **Framing Architecture (pedagogical pipeline):**
  `Target Baseline & Goal` -> `Ordered Cognitive Lens Pipeline` -> `2–5 Load-Bearing Domain Terms` -> `Active Verification / Self-Check`.
- **High-leverage Stage 1 constraint questions (pick the unsettled 2–3):**
  - What is your current starting point (zero background, familiar with adjacent concept X, or already using it in production)?
  - What is the learning target (core mental model in 10 minutes, debugging/trade-off intuition, or ability to design/apply it)?
  - What feels fuzzy or confusing right now (or which specific mechanism branch from the vocabulary map do you want to anchor on)?
- **What to keep open in the Stage 2 prompt:** Exact example choices, sub-headings, and analogies—specify the cognitive job and learner level so the downstream model adapts organically instead of filling a rigid lecture outline.

### Archetype C — Deep Research (Domain, Mechanism & Trade-Off Exploration)

Use when the user wants to survey an unfamiliar domain, dissect an Agent Harness or framework mechanism, or compare competing engineering approaches.

- **Framing Architecture (open inquiry skeleton):**
  `Core Question & Real Context` -> `Verified Constraints` -> `2–5 Mechanism-Level Anchor Terms` -> `Explicit Room for Alternatives / Counter-Assumptions`.
- **High-leverage Stage 1 constraint questions (pick the unsettled 2–3):**
  - Which mechanism branch from the vocabulary map is the primary focus?
  - What operational context or constraint makes generic advice useless (scale, latency, trust boundary, stack)?
  - Are you mapping the landscape of competing designs, or evaluating trade-offs against a specific failure mode?
- **What to keep open in the Stage 2 prompt:** Competing mechanisms outside the named terms, literature/tool selection, and answer structure.

---

## 2. Cognitive Lens Role Table (Rule: Role Ownership & Logical Order)

Do **not** cap frameworks by an arbitrary number, and never pile overlapping frameworks as decorative buzzwords. Include a lens **only when it owns a distinct, non-overlapping cognitive job**, ordered along a coherent causal progression:

| Cognitive Lens | Distinct Job Owned | Best Reach-For Signal | Misuse / Anti-Pattern to Reject |
|---|---|---|---|
| **First Principles（第一性原理）** | Strip conventions and jargon down to irreducible axioms, then derive *why* the mechanism must exist from those axioms. | User feels drowned in surface jargon, memorizes rules without knowing why, or wants deep causal derivation. | Repeating textbook definitions under a "First Principles" heading without deriving from axioms. |
| **Occam's Razor（奧卡姆剃刀）** | Prune incidental complexity, secondary flags, and edge-case noise until only the minimal load-bearing mental model remains. | Topic has bloated ecosystem surface area (e.g., Kubernetes, distributed consensus) and user needs the 20% core first. | Oversimplifying away a core invariant needed to understand how the mechanism actually works. |
| **Contrastive & Failure-Mode Framing（對比與失效邊界）** | Calibrate boundaries by contrasting neighbor concepts (`A vs. B`) and showing the exact conditions where the model or abstraction breaks. | User confuses adjacent mechanisms or wants production judgment rather than toy intuition. | Listing generic "pros and cons" instead of concrete breaking conditions. |
| **Minimal Working Ladder（最小可運行階梯）** | Progress from a tiny runnable/traceable toy example to one realistic production complication so abstract rules become concrete. | User learns fastest by tracing state transitions, code, or real examples rather than pure prose. | Jumping straight to a full production architecture or giving a toy example with no bridge to real failure modes. |
| **Feynman Technique（費曼學習法）** | Force active recall through plain-language explain-back, probing hidden assumptions and exposing where the learner's mental model cracks. | User thinks they "read and got it" but cannot explain, debug, or apply it independently. | Turning Feynman into passive "ELI5 storytelling" with no active explain-back or gap check. |

### Valid Multi-Lens Pipelines (Coherent Role Ownership)

- **Zero-to-Core Fast Mastery:** `First Principles` (derive axioms) -> `Occam's Razor` (prune to minimal mental model) -> `Feynman Technique` (active explain-back check on one concrete scenario).
- **Clear Confusion / Production Judgment:** `Contrastive & Failure-Mode Framing` (separate `A vs. B` and breaking points) -> `Minimal Working Ladder` (trace one failure case).
- **Deep Technical Comprehension:** `First Principles` (why the constraint forces this design) -> `Contrastive & Failure-Mode Framing` (where competing designs diverge) -> `Feynman Technique` (probe edge-case understanding).

### Invalid Stacking (Always Reject)

- Listing multiple lenses in one sentence without distinct roles (e.g., "請用第一性原理、奧卡姆剃刀、費曼學習法、蘇格拉底提問法、80/20 法則教我 X").
- Forcing the downstream model to output one rigid section per framework name instead of integrating the sequence naturally.

---

## 3. Practitioner Phrasing Bridge (`口語 → 專業表達對照`)

Render 2–4 compact pairs **outside** the copy-ready prompt block so novices immediately learn how practitioners name mechanisms and frame problems without bloating the prompt itself.

Format:
- `「<user's lay wording or novice habit>」` → `「<practitioner phrasing embedding exact English mechanism terms + framing angle>」`

Examples:
- **Bugfix:**
  - `「偶爾會重複扣款，幫我修掉」` → `「重試路徑在 at-least-once delivery 下缺乏 idempotency key，導致重複副作用」`
  - `「改好不要壞就好」` → `「先建立 minimal repro 鎖定重現條件，修復後驗證既有正常路徑無回歸（non-regression）」`
- **Architecture:**
  - `「這支檔案太亂了想拆開」` → `「釐清 state ownership 與 module boundary，先確認高內聚資料結構與對外契約再抽離邊界」`
- **Learning:**
  - `「幫我介紹一下 Raft」` → `「從分散式共識面臨的 split-brain 與網路分區公理出發，先建構 leader election 與 log replication 的最小心智模型，再測驗我對邊界失效的理解」`

---

## 4. Draft-Prompt Leverage Diagnosis (`槓桿診斷`)

Include **only** when the user pasted an existing rough prompt to strengthen or rewrite (omit on from-scratch runs). Keep to **2–3 tight bullets** showing concrete leverage gains:

- `<原版瓶頸（如：症狀與臆測混在一起／缺少可觀測驗收／堆疊人設與衝突模板／術語過泛）>` → `<改版槓桿點（如何改寫與為何提升下游模型品質）>`
