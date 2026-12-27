---
name: drill-with-docs
description: "User-driven point-to-line-to-plane exploration paired with living documentation (Living Concept Doc and GLOSSARY.md): grounds answers in source truth, maps explored concepts and the remaining Knowledge Frontier, and synthesizes a holistic mental model as the user drills. Use only when the user types /drill-with-docs."
argument-hint: "[optional question, path, --doc <path>, or --no-write]"
disable-model-invocation: true
---

# Drill with Docs (Point -> Line -> Plane)

Build a holistic mental model from the bottom up. While top-down converging interviews narrow from surface to line to point to lock boundaries, `/drill-with-docs` runs the exact dual: the user drives the questions from a single **Point**, traces connecting **Lines**, and expands outward until the full **Plane** (whole mental model) is clear and captured in living documentation.

Reply in the user's language while preserving exact English code identifiers, file paths, and practitioner terms.

## Invocation and options

```text
/drill-with-docs Why does the worker use a channel instead of a queue?
/drill-with-docs src/auth
/drill-with-docs --doc docs/drill/auth-flow.md
/drill-with-docs --no-write How does Raft leader election prevent split brain?
```

| Option or input | Default | Effect |
|---|---|---|
| Question, topic, file, or folder | Ask one opening prompt if bare | Sets the starting Point or subject scope (local codebase/docs, external technical domain/RFC/paper, or user problem space). |
| `--doc <path>` | Proposed on first crystallization (`docs/drill/<topic-slug>.md`) | Pins the **Living Concept Doc** path immediately. If the file exists, enters Resume Mode. |
| `--no-write` | Off | Keeps the entire session read-only while still running the Point -> Line -> Plane loop. |

## Core guardrails

1. **Ground before answering:** Verify claims against real sources before replying. Dispatch `corn-explore` or `corn-search` for local codebases and repo docs; dispatch `corn-web-research` for external technical domains, specs, or papers. Cite exact `path:line`, command output, or primary sources.
2. **Correct false premises immediately:** When the user's question rests on a premise contradicted by source truth, surface the contradiction with evidence first, then answer the corrected question. Never extrapolate from an unverified assumption.
3. **Zero-guess docs:** Write only verified facts or explicitly user-confirmed design assumptions into settled sections of the **Living Concept Doc** and `GLOSSARY.md`. Mark unverified hypotheses as `unverified` or keep them in the **Knowledge Frontier**.
4. **User holds the steering wheel:** Suggest optional expansion angles every turn, and let the user pick any angle, ask a completely new question, pivot, or stop at any time.

## Workflow

### Step 1. Establish entry or resume state

Inspect the invocation and route cleanly:

- **Resume Mode** (`--doc <path>` or an explicit path pointing to an existing **Living Concept Doc**): Read the file (and `GLOSSARY.md` if present) to restore the existing **Concept Map** and **Knowledge Frontier**. Summarize where the session left off in 2-3 lines and invite the user's next Point.
- **Concrete Point** (a specific question): Proceed directly to Step 2.
- **Broad topic or repository** (no specific question yet): Ground the subject first, present a compact 3-5 node starting anchor map, and ask the user to pick the first Point to drill.
- **Bare invocation** (no input and no prior context): Ask one short question to learn which question, file, or concept to drill first.

Done when the session has either a hydrated Concept Map (Resume Mode), a concrete starting Point, or a clear opening prompt awaiting the user.

### Step 2. Run the Point -> Line -> Plane turn loop

On every user question, execute in order:

1. **Ground the Point:** Check local files/docs via `corn-explore` or `corn-search`, or external primary sources via `corn-web-research` when verification is needed.
2. **Sync living docs (when enabled):** Read [`references/doc-template.md`](references/doc-template.md) before creating or editing any documentation file.
   - If `--no-write` is off and no path has been confirmed yet, wait until the first turn where verified concepts crystallize, then propose the target path (`docs/drill/<topic-slug>.md`, plus `GLOSSARY.md` when project-specific canonical terms emerge) and confirm once.
   - Once the path is confirmed (or pre-set via `--doc <path>`), update the **Living Concept Doc** inline on every turn that adds verified understanding. Update `GLOSSARY.md` inline whenever a project-specific domain term or boundary crystallizes, matching the target repo's existing `GLOSSARY.md` language. Offer an ADR only when all three high-bar criteria in [`references/doc-template.md`](references/doc-template.md) are met and the user confirms.
   - **Scope drift:** Answer tangential questions directly. If related, link briefly inside the current doc. If two or more consecutive turns drill an unrelated independent topic, offer to split a second `docs/drill/<new-topic>.md` and let the user decide.
3. **Deliver the compact 5-part turn reply:**
   - **Point (Grounded Answer):** Direct answer to this turn's question with verified evidence (correcting any false premise first).
   - **Line (New Connections):** 1-3 newly revealed relationships (cause/effect, upstream/downstream links, boundary contrasts, or cleared misconceptions) connecting this Point to the wider system.
   - **Plane (Compact Concept Map):** Concise tree or node table showing the current mental model with status markers: `●` understood, `◐` partial, and `○` unexplored (**Knowledge Frontier**). Across long sessions, show the top-level plane plus this turn's delta in chat while keeping full details in the **Living Concept Doc**.
   - **Next Drill Angles (2-4 optional leads):** Tag each option by expansion axis: `[Deepen Point]` (mechanism or edge case), `[Trace Line]` (upstream/downstream interaction), or `[Zoom to Plane]` (system invariant or trade-off), then return control to the user.
   - **Doc Sync (1 line):** Report which file and section changed this turn (or state `read-only` / awaiting path confirmation).

Done for the turn when all 5 parts are grounded, concise, and consistent with disk state.

### Step 3. Wrap up with a Synthesis Pass

End the session whenever the user signals stop (for example "enough", "wrap up", or "finalize"). In addition, when every top-level branch of the active Plane reaches `●`, proactively ask whether the user wants to finalize, drill deeper into a specific branch, or expand the Plane outward.

On wrap-up:

1. If writes are enabled, run a final **Synthesis Pass** on the **Living Concept Doc** following [`references/doc-template.md`](references/doc-template.md): deduplicate entries, tighten the top-level mental model, verify all cited file paths and links, and leave remaining `○` items cleanly listed under **Knowledge Frontier**.
2. Report the final doc path(s), any `GLOSSARY.md` terms added, and any remaining open gaps.

Done when the living documentation is self-contained, verified against sources, and free of unverified guesses.
