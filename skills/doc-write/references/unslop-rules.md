# Unslop rules catalog

Scan edited documentation against every active rule below and rewrite matches while keeping exact technical meaning. Rule numbers stay stable so reviews can cite them directly.

## Wording and phrasing

- **R1. Cut trailing "-ing" filler clauses.** Remove participle tails that add no new fact ("highlighting...", "ensuring...", "providing...").
- **R2. Remove vague attributions.** Delete phrases like "experts recommend" or "industry standard". Name the primary source or state the concrete mechanism.
- **R3. Ban AI buzzwords.** Cut: additionally, crucial, delve, enhance, foster, landscape, pivotal, robust, seamless, showcase, testament, underscore, vibrant, comprehensive.
- **R4. Use plain verbs.** Write "is", "has", and "use" instead of "serves as", "stands as", "boasts", "features", "utilize", or "leverage".
- **R5. Cut "not just X, but Y".** State the real point directly.
- **R6. Do not force ideas into threes.** List the actual number of items (two, four, or five) instead of padding or trimming to a triad.
- **R7. One name per thing.** Pick one canonical term and repeat it instead of rotating synonyms across sentences.
- **R8. Check "from X to Y" ranges.** Keep the pattern only when X and Y sit on a real scale.
- **R9. Cut filler phrases and hedging.** Turn "in order to" into "to". Delete "it is important to note that" and stacked hedges. Use at most one hedge ("may") when uncertainty is real.
- **R10. Ban abstract metaphor nouns.** Replace substrate, wedge, vector, nexus, primitive, harness, surface, scaffolding, paradigm, north star, and flywheel with the concrete component or mechanism.
- **R11. Cut figurative verbs and personified code.** State what the code does literally.
- **R12. Say what it does, not how it feels.** Give the mechanism, constraint, or measured number. Delete any sentence that could appear unchanged in another project's docs.
- **R13. Cut adverbs or pick a stronger verb.** Remove "simply", "easily", "quickly", "significantly", and "seamlessly". Give the actual step or number.
- **R14. Write complete sentences.** Keep articles and verbs intact, and spell out prose arrows or abbreviations outside code blocks and tables.

## Structure and punctuation

- **R15. One idea per sentence.** Split any sentence a reader has to read twice.
- **R16. Prefer active voice.** Name the actor unless it is unknown or irrelevant.
- **R17. No em dashes, en dashes, or connector dashes in user-facing documentation.** In READMEs, guides, RFCs, PR descriptions, and changelogs, replace them with a period or a comma (do not stuff the same aside into parentheses as a workaround). This rule targets human-facing technical documentation, not internal agent prompts or `SKILL.md` rule tables.
- **R18. Use colons only before lists or examples.** Never use a colon mid-sentence as a connector.
- **R19. No bold-label restatements.** Cut `**Performance:** Performance improved by 20%`. A bold lead-in ending with a period that introduces new detail is fine.
- **R20. Do not bold every proper noun or acronym.** Reserve bold for lead-ins, UI labels, and real emphasis.
- **R21. Sentence case headings.** Capitalize only the first word and proper nouns in English headings.
- **R22. No decorative emojis.** Keep status symbols only when a repository explicitly defines them in a schema or legend.
- **R23. Straight quotes.** Use `"` and `'` in English prose and code. In Traditional Chinese prose, use standard full-width punctuation (`「」`, `，`, `。`, `、`, `：`) consistently without mixing half-width commas or curly English quotes.
- **R24. No chatbot framing or generic conclusions.** Delete praise openers, agreement padding, "I hope this helps", "Let me know if...", and hollow summary paragraphs. End on the last concrete fact or next step.

## Traditional Chinese technical prose checks

When editing Traditional Chinese documentation alongside or instead of English:

- **ZH1. Cut translationese and padding.** Replace 「旨在提供」、「透過...來實現...」、「值得注意的是」、「強大且靈活的」、「全面性的」 with direct verbs and concrete facts.
- **ZH2. Preserve canonical identifiers.** Keep file paths, flags, API names, and standard English technical terms verbatim rather than inventing awkward literal translations.
- **ZH3. Keep punctuation consistent.** Avoid half-width slashes stacked into long chains (`A/B/C/D`); use `、` or split into separate clauses.
