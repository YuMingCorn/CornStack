---
name: lexicon
description: "Translates a domain's specialist vocabulary for humans into verified Nouns, Verbs, and Adjectives (original term, Chinese translation, plain intuition, usage boundary, combinations, and A-vs-B distinctions) from a topic, codebase, or document. Use only when the user types /lexicon."
argument-hint: "[domain, topic, file path, or codebase area; default: current topic]"
disable-model-invocation: true
---

# Domain Lexicon Translator

Extract a domain's real specialist vocabulary and translate it into human-usable language grouped by **Nouns**, **Verbs**, and **Adjectives**, so the human can read primary sources, talk to practitioners, and write high-precision prompts.

Optional argument: `[domain, topic, file path, or codebase area; default: topic in the current conversation]`. Talk to the user in the language they use (default Traditional Chinese for explanations, keeping authoritative English terms alongside).

Read-only by default: change no project files unless the user explicitly asks to save a glossary file.

---

## Workflow

Execute these four steps in order.

### 1. Ground the Vocabulary

Collect real terms from primary material before writing a single definition:
- **Local codebase or document**: inspect actual files, types, function names, configs, or docs (delegate broad scans to `explore` or `search`).
- **External discipline or technology**: verify canonical terms and practitioner usage against primary docs, specs, or papers (delegate web lookups to `web-research` when unsure or for fast-moving fields).
- **Filter strictly**: keep terms that carry real precision or unlock domain thinking; drop generic words and invented jargon.

**Done when:** you have a verified core set covering all three word classes (typically 6-10 Nouns, 5-8 Verbs, 5-8 Adjectives, scaled to topic size).

### 2. Classify and Translate by Part of Speech

Present three separate tables in this exact order:

1. **名詞（Nouns — 核心實體、架構單位、角色與機制）**：What exists in this domain?
2. **動詞（Verbs — 關鍵操作、狀態轉換、工程動作）**：What do practitioners or the system do?
3. **形容詞（Adjectives — 品質量詞、狀態標籤、設計取捨）**：How do practitioners judge or describe state and quality?

Every table uses the same four columns:

| 原詞 (Term) | 領域譯名 | 一句白話直覺 | 使用時機與邊界 |
|---|---|---|---|

Rules for each cell:
- **原詞 (Term)**: canonical spelling and part-of-speech form (use base verb form for Verbs, adjective form for Adjectives; note standard abbreviation if practitioners use it).
- **領域譯名**: idiomatic Chinese translation used in the field (keep widely untranslated terms paired with a short Chinese gloss rather than forcing awkward literal translations).
- **一句白話直覺**: one concrete sentence a human grasps in 3 seconds, no circular definitions.
- **使用時機與邊界**: when to reach for this word, or which adjacent concept it excludes.

**Done when:** all three tables are populated with distinct, non-overlapping specialist terms and every cell satisfies the four rules.

### 3. Build the Human Handover Pack

Help the human immediately use these words in prompts, reviews, and reading:

1. **易混詞辨析（`A vs. B`）**: pick 2-4 pairs that newcomers routinely conflate and state the exact boundary in one crisp comparison per pair.
2. **實戰組合句（Noun x Verb x Adjective）**: write 3-5 realistic sentences or prompt snippets combining terms from all three tables, bolding the domain terms so the human sees how practitioners chain them together.
3. **延伸查詢關鍵字（Search Cues）**: list 3-5 exact English phrases to search primary docs or papers deeper.

**Done when:** every term bolded in the combination sentences appears in Step 2, and every `A vs. B` pair draws a testable distinction.

### 4. Output Check

Before replying, verify:
- Nouns, Verbs, and Adjectives are strictly separated (no nouns drifting into the adjective table or verbs disguised as nouns).
- Every term is real and verified against the source material.
- No files were modified unless explicitly requested.
