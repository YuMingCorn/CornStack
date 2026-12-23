# Living Documentation Templates and Sync Rules

Load this reference before creating or editing a **Living Concept Doc**, `GLOSSARY.md`, or an ADR proposal during a drill session.

## 1. Living Concept Doc (`docs/drill/<topic-slug>.md`)

Synthesize understanding into a clean, re-readable mental model. Never dump raw chat transcripts or unedited Q&A logs.

Write in the user's language while preserving exact English code identifiers, file paths, and practitioner terms.

```md
# <Topic Title>

> Status: In progress | Synthesized
> Scope: <Repository paths, external domain, or problem space>
> Last updated: <YYYY-MM-DD>

## Plane (Mental Model Overview)

<2-4 crisp sentences summarizing the whole system/concept as currently understood. Tighten this section as new Lines connect.>

### Concept Map

- ● **<Top-Level Area A>** — <1-line takeaway>
  - ● `<Mechanism / Component A1>` (`path/to/file:line` or source)
  - ◐ `<Mechanism / Component A2>` — <what is clear vs. still open>
- ○ **<Top-Level Area B>** — <why it matters / what is unknown>

## Lines (Key Mechanisms and Relationships)

Group verified insights by mechanism or relationship rather than chronological turn order:

### <Mechanism or Boundary Name>
- **What it is:** <Concrete explanation grounded in verified source>
- **Connects to:** <Upstream/downstream component or contrasting concept>
- **Evidence:** `path/to/file:line` (or primary URL + date)

## Clarified Misconceptions (Optional)

Include only when a false premise or subtle trap was corrected during drilling:
- **Initial assumption:** <What seemed true>
- **Verified reality:** <What source truth actually does> (`path/to/file:line`)

## Knowledge Frontier (Open Gaps)

- ○ `<Unexplored question, boundary, or edge case>` — `[Deepen Point | Trace Line | Zoom to Plane]`
- ○ `<Unverified hypothesis waiting for source check>` (`unverified`)
```

### Inline update rules

- **Merge by concept, not by turn:** Fold each new turn's insight into the right section under **Plane** and **Lines** instead of appending a growing chronological log.
- **Promote status monotonically when verified:** Move nodes from `○` -> `◐` -> `●` only when backed by verified source evidence or explicit user confirmation.
- **Keep Zero-Guess discipline:** Never move an unverified inference into **Plane** or **Lines** without marking it `unverified`; prefer keeping it in **Knowledge Frontier**.
- **Synthesis Pass at wrap-up:** Change `Status` to `Synthesized`, tighten **Plane (Mental Model Overview)** so a cold reader understands the whole picture in under a minute, remove duplicate bullets, re-verify every local `path:line` link, and keep remaining `○` items actionable for a future Resume Mode session.

## 2. `GLOSSARY.md` Inline Sync Rules

Update `GLOSSARY.md` only when drilling inside a project repository and a **project-specific canonical term or concept boundary** crystallizes (skip generic programming terms).

- **Match repo language:** Write entries in the same language as the repository's existing `GLOSSARY.md` (if creating a new `GLOSSARY.md` in an English repo, use English; in a Traditional Chinese repo, use Traditional Chinese).
- **Vocabulary only:** Keep definitions to 1-2 tight sentences describing what the concept **is**, never implementation details or narrative walkthroughs.
- **Format:**

```md
**<Canonical Term>**:
<One or two tight sentences defining the concept; bold other glossary terms when referenced.>
_Avoid_: <Synonym 1>, <Synonym 2>
```

- Create `GLOSSARY.md` lazily only when the user approves writing it for a project that does not have one yet.

## 3. ADR Proposal Bar (Rare, Opt-In Only)

Never create an ADR silently during exploration. Offer to record an ADR under `docs/adr/NNNN-slug.md` **only** when all three criteria hold and the user explicitly confirms:

1. **Hard to reverse:** Changing direction later carries meaningful cost.
2. **Surprising without context:** A future reader would ask why it works this way.
3. **Real trade-off:** Genuine alternatives existed and one was chosen for concrete reasons.
