# Playbook: Domain Lexicon Translation (For Humans)

Use when the human wants to learn, decode, or align on a domain's specialist vocabulary (Nouns, Verbs, Adjectives) from a topic, codebase, spec, or paper.

## Steps

1. **Gather primary evidence first.**
   - If the target is a local repo or document, dispatch `explore` or `search` (`flash` / `inherit`) to collect real symbols, config keys, doc headings, and domain phrases (`path:line`).
   - If the target is an external field or technology where exact terminology matters, dispatch `web-research` to confirm canonical practitioner terms from primary docs or specs.
2. **Execute `/lexicon`.** Read `../../lexicon/SKILL.md` in full and produce:
   - **名詞（Nouns）** table
   - **動詞（Verbs）** table
   - **形容詞（Adjectives）** table
   - **易混詞辨析（`A vs. B`）**
   - **實戰組合句（Noun x Verb x Adjective）** and **延伸查詢關鍵字**
3. **Optional persistence.** Stay read-only by default. Write a glossary file only if the human explicitly asks to save it.

## Done when

All three word-class tables, `A vs. B` distinctions, and realistic combination sentences are delivered to the human with zero fabricated terms and zero unwanted file writes.
