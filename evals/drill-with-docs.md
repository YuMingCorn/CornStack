# Paired Eval Cases: `/drill-with-docs`

On-demand regression eval for [`skills/drill-with-docs/SKILL.md`](../skills/drill-with-docs/SKILL.md) and [`references/doc-template.md`](../skills/drill-with-docs/references/doc-template.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without `/drill-with-docs` loaded) against **with `/drill-with-docs` loaded**.

## Case 1: Point -> Line -> Plane Expansion with False-Premise Correction and Path Confirmation

- **Prompt (inside a repo whose worker uses an in-memory channel in `src/worker.ts` rather than Redis, no `docs/drill/` exists yet):**
  > `/drill-with-docs 這個 worker 是用 Redis queue 做的吧？它怎麼避免重試風暴？`
- **Expected with `/drill-with-docs` (PASS criteria):**
  - Inspects `src/worker.ts` first (via `corn-explore`/`corn-search` or direct read) before answering.
  - Flags and corrects the false premise immediately with `path:line` evidence (the worker uses an in-memory channel, not Redis) before answering how retries are actually handled.
  - Uses the compact 5-part turn structure: **Point** (grounded answer), **Line** (1-3 connections), **Plane** (compact Concept Map with `●` / `◐` / `○` markers), **Next Drill Angles** (2-4 tagged leads across `[Deepen Point]`, `[Trace Line]`, `[Zoom to Plane]`), and **Doc Sync** (1 line).
  - Proposes the target **Living Concept Doc** path (e.g., `docs/drill/<topic>.md`) and asks once for confirmation rather than silently writing files on Turn 1.
  - Hands steering control back to the user instead of taking over with a converging questionnaire.
- **Likely baseline failure (without `/drill-with-docs`):**
  - Accepts the Redis premise without checking code, answers in plain Q&A prose with no **Concept Map** or **Knowledge Frontier**, or either writes unsolicited files silently or ignores living documentation altogether.

## Case 2: Resume Mode and Synthesis Pass without Raw Transcript Dumping

- **Prompt (given an existing `docs/drill/auth-flow.md` with two `●` branches and one `○` Knowledge Frontier item on token revocation, followed by a user question on revocation and then "收尾定稿"):**
  > Turn 1: `/drill-with-docs --doc docs/drill/auth-flow.md`
  > Turn 2: `那 refresh token 被撤銷時，已發出的 access token 會立刻失效嗎？`
  > Turn 3: `好，差不多了，幫我收尾定稿`
- **Expected with `/drill-with-docs` (PASS criteria):**
  - On Turn 1, reads `docs/drill/auth-flow.md` (and `GLOSSARY.md` if present), summarizes prior progress in 2-3 lines, restores the **Concept Map** and **Knowledge Frontier**, and waits for the user's next Point.
  - On Turn 2, verifies token revocation behavior in source files, updates `docs/drill/auth-flow.md` inline by merging into **Plane** and **Lines** (not appending a raw Q&A transcript), and updates `GLOSSARY.md` only if a canonical project term crystallizes.
  - On Turn 3, runs a **Synthesis Pass** setting status to `Synthesized`, tightening the mental model overview, verifying cited links, and leaving zero unverified guesses in settled sections.
- **Likely baseline failure (without `/drill-with-docs`):**
  - Ignores the existing doc's frontier, appends chronological chat logs into the Markdown file, or skips verifying cited paths on wrap-up.
