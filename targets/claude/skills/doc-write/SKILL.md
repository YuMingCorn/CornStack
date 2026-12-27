---
name: doc-write
description: "Write, rewrite, or tighten technical documentation, READMEs, RFCs, PR descriptions, and commit messages using Diataxis structure, plain sentence rules, AI-slop removal, and scenario-based README blueprints. Use only when the user types /doc-write."
argument-hint: "[optional file, flag (--mode/--unslop-only/--drift-audit), or goal]"
disable-model-invocation: true
---

# Technical writing and documentation polish

Write and edit documentation so a tired engineer understands it on the first read. Ground every path, flag, command, and count in the repository, cut AI phrasing, and match the document structure to the reader's task.

## Invocation and options

Run `/doc-write` with a file path, pasted text, or a plain-language goal:

```text
/doc-write README.md
/doc-write 幫我重寫這份 CLI 工具的 README
/doc-write 精簡並去 AI 味 docs/design.md
/doc-write 寫這個分支的 PR description
```

Optional focus flags or intents:

| Intent or flag | Default | Effect |
|---|---|---|
| Target file, diff, or pasted text | Ask or inspect working tree | Scopes reading and editing to the chosen document or branch diff. |
| `--mode <kind>` | Auto-detected | Locks structure to `readme`, `tutorial`, `how-to`, `reference`, `explanation`, `pr`, or `commit`. |
| `--readme <scenario>` | Auto-detected from repo files | Picks a scenario blueprint from [`references/readme-blueprints.md`](references/readme-blueprints.md). |
| `--unslop-only` | Off | Keeps existing section structure and only removes AI patterns, filler, and unclear phrasing. |
| `--drift-audit` | Off | Audits target docs against current source code and latest ADRs to list contradictions, stale claims, and obsolete files for pruning (read-only until approved). |
| `--review-only` | Off | Reports concrete line-level edits without modifying files on disk. |

## Workflow

### Step 1: Pick the mode and ground every fact

1. Identify the document type before writing or editing:
   - **README (`readme`):** Read [`references/readme-blueprints.md`](references/readme-blueprints.md) and match the repository to one primary scenario (`cli`, `library`, `service`, `plugin`, `monorepo`, or `internal`).
   - **Tutorial:** Learning by doing. State what the reader builds, give each step a visible result, and link out long explanations.
   - **How-to:** Steps to finish a concrete task. Assume competence, focus on actions, and allow branches when real choices exist.
   - **Reference:** Dry, complete facts for lookup. Mirror the real structure of the API, CLI, or config.
   - **Explanation:** Context, constraints, trade-offs, and why a choice was made. Keep opinions here and nowhere else.
   - **PR description or commit message:** Briefing a reviewer can read in under a minute. Lead with why and what changed, link raw logs or tables instead of pasting them, and skip Diataxis mode rules.
   - Keep one document in one mode. Split and link when a page tries to be both a tutorial and a full reference.
2. Verify every factual claim against the workspace before drafting:
   - Read real manifests, entrypoints, scripts, and configs to verify file paths, symbol names, CLI flags, environment variables, and counts.
   - If a claim cannot be checked from local files or command output, omit it or mark it for the user to confirm.
   - For product UI copy strings, follow the repository's own copy guidelines rather than documentation rules.

Step 1 is complete when the mode (and README scenario, if applicable) is chosen and every file path, flag, command, and count to be cited is verified from source.

### Step 2: Structure and draft with clear sentences

Apply these layered rules while writing or reorganizing:

1. **Direct and reader-centered:**
   - Address the reader as "you" in present tense (in Traditional Chinese, use direct imperative phrasing without filler politeness).
   - State who does what in active voice. Use passive voice only when the actor is unknown or irrelevant.
   - Write real symbol, file, flag, and command names in code font, and UI elements in bold.
   - Use sentence case for headings, one `h1` per page, and no skipped heading levels.
   - Use numbered lists for ordered steps and bullets for unordered items. Introduce each list with a complete sentence and keep items parallel.
   - Use link text that names the destination rather than "click here".
2. **One thought per sentence:**
   - Put conditions and warnings before the action they guard.
   - Keep one instruction per sentence in procedures, and split instructions over about 20 words or statements over about 25 words when splitting improves clarity.
   - Mix sentence lengths so prose stays readable; keep a longer sentence only when it carries one unified thought.
   - When a rule makes a sentence awkward, rewrite the sentence another way or keep the clearer phrasing.
3. **Unambiguous syntax:**
   - Place modifiers such as "only" and "not" directly beside the word they modify.
   - Break up stacked noun strings and make every "it", "they", and "this" point to one obvious antecedent.
   - Use periods and commas instead of semicolons, em dashes, slashes, or "(s)".
   - Name each concept with one consistent term everywhere (match the repo's `GLOSSARY.md` when one exists).
   - Drop idioms, colloquialisms, Latin abbreviations, "etc.", and filler adverbs ("simply", "easily", "quickly", "please").
   - In bilingual docs (such as `README.md` and `README.zh-TW.md`), keep headings, tables, flags, and code examples structurally symmetric, preserve canonical English technical identifiers, and match natural Traditional Chinese phrasing.

Step 2 is complete when the document fits its chosen mode, avoids mixed Diataxis sections, and reads cleanly on the first pass.

### Step 3: Run the unslop pass

Read [`references/unslop-rules.md`](references/unslop-rules.md) and scan the entire draft from top to bottom. Rewrite every hit while preserving exact technical meaning and tone:

- Strip AI vocabulary, abstract metaphor nouns, trailing "-ing" filler clauses, forced triads, and vague attributions.
- Replace "serves as", "boasts", "features", "utilize", and "leverage" with "is", "has", and "use".
- Remove em dashes, en dashes, decorative emojis, curly quotes, mid-sentence connector colons, redundant bolding, and chatbot openers or sign-offs.
- Cut any generic sentence that could sit unchanged in another project's documentation. Name the concrete mechanism, file, or number instead.

Step 3 is complete when every rule in [`references/unslop-rules.md`](references/unslop-rules.md) has been checked against the edited text.

### Step 4: Verify ground truth and deliver

1. Re-check every file path, relative link, command snippet, flag, and count in the edited document against the repository.
2. When a doc states a count or directory tree, include or run the command that confirms it is accurate right now.
3. If `--drift-audit` is set, compare target docs against live source files, configs, and the latest accepted ADRs; report a prioritized table of contradictions, stale sections, and obsolete files/artifacts to delete or rewrite without editing or deleting files until the user approves.
4. If `--review-only` is set, output the proposed edits without writing files. Otherwise write the updated file (and sync any paired translation file if requested or required by repo rules).
5. Report what changed, which mode or README blueprint was applied, the main slop patterns removed, and any claims that could not be verified locally.

Step 4 is complete when all paths, links, commands, and counts in the updated doc are verified against the repo and no unverified factual claims remain.
