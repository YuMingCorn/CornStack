---
name: create-diagram
description: "Generate verified software diagrams (arch, deps, flow, seq, erd, state, class, suite) from code or specs as Mermaid Markdown or rendered .svg/.png via installed CLI tools, with Static Grounding and corn-checker review. Use only when the user types /create-diagram."
argument-hint: "[optional path, --type, or topic]"
disable-model-invocation: true
---

# Software diagram generator

Generate verified diagrams from source code or system designs. Emit verified Mermaid Markdown (plus repo-relative `path:line` evidence tables) by default across `arch`, `deps`, `flow`, `seq`, `erd`, `state`, `class`, and `suite`. When the user explicitly requests rendered image files (`.svg` or `.png`), detect and invoke an already-installed native CLI renderer (`mmdc`, `d2`, Graphviz `dot`, or `plantuml`) without bundling any scripts.

## Invocation and options

```text
/create-diagram
/create-diagram src/auth
/create-diagram --type seq 畫登入驗證時序圖
/create-diagram --type deps --render svg 輸出相依圖到 docs/diagrams
```

| Intent or flag | Default | Effect |
|---|---|---|
| Target path or topic | Workspace root or picker | Scopes grounding to one folder, module, or design/RFC prompt. |
| `--type <kind>` | Auto-selected from target | `arch` (C4 L1–L3), `deps` (Dependency review), `flow` (Flowchart), `seq` (Sequence), `erd` (ERD), `state` (State Machine), `class` (Class/Type), or `suite` (multi-view **Diagram Suite**). |
| `--render <svg\|png>` | Off (Mermaid Markdown) | When explicitly requested, renders `.svg`/`.png` using an installed CLI (`mmdc`, `d2`, `dot`, or `plantuml`); falls back to Mermaid Markdown with a notice if none is installed. |
| `--out <dir>` | Inline or `docs/diagrams/` | Target directory for `.md`, `.svg`, or `.png` deliverables. |
| `--draft` | Off | Skips `corn-checker` **Independent Visual Check**; author self-checks and labels output as a draft. |

## Workflow

### Stage 0: Preflight

1. **Detect CLI renderers only if requested:** if the user explicitly asked for `.svg` or `.png`, check `command -v` / `Get-Command` for `mmdc`, `d2`, `dot`, and `plantuml`. Otherwise stay pure-text Mermaid Markdown.
2. **State the preparation plan:** confirm output mode (Mermaid Markdown or CLI `.svg`/`.png`), grounding mode (**Grounded** read-only **Static Grounding** on source code, never executing the target app; or **Conceptual / Proposed** from user prompt/design doc with zero fabricated `path:line`), scan scope, `--type`, and `--out`.
3. **Pick type without blocking:** if target or intent is given, select the matching `--type` and proceed. If both are missing, pause and offer this picker (in autonomous runs, default to `arch` on the workspace root):
   1. Architecture (`arch` — C4 L1 Context, L2 Container, or L3 Component)
   2. Dependency review (`deps` — layered direction, Fan-in/Fan-out, cycles)
   3. Flowchart (`flow` — control flow, policy gates, or data pipeline)
   4. Sequence (`seq` — cross-module runtime interaction over time)
   5. Data model (`erd` — Entity-Relationship diagram)
   6. State machine (`state` — lifecycle and transitions)
   7. Class / type hierarchy (`class` — interfaces and contracts)
   8. Full **Diagram Suite** (`suite` — overview + subsystem drill-downs + `README.md`)

### Stage 1: Static Grounding

- **Grounded mode (codebase target):** never guess structure and never execute target application code. Dispatch read-only subagents scaled to scope:
  - **Small scope (<= ~15 source files):** 1 `corn-explore` (layout, manifests, **Entry Points**, `GLOSSARY.md`, ADRs) + 1 `corn-search` (imports, calls, boundaries with repo-relative `path:line`).
  - **Medium/large repo, `deps`, or `suite` (two-wave + cross-check):**
    1. *Wave 1:* `corn-explore` maps directory topology, **Entry Points**, manifests, architecture docs, and top-level **Module** boundaries.
    2. *Wave 2:* parallel `corn-search` subagents per subsystem returning owned files, **Entry Points** (`path:line`), inbound/outbound **Dependencies** (`sync`/`async`/`dispatch` + `path:line`), external services, and dynamic hooks marked `? / runtime-bound`.
    3. *Pre-render cross-check (`deps` and large suites):* dispatch 1 read-only `corn-audit` to verify the merged dependency graph against real source imports (catching ghost edges, hidden reverse cycle edges, and non-relative paths).
  - Obtain exact repo-relative `path:line` anchors from `rg -n`, `grep -n`, or `Select-String` (never hand-count lines and never embed local absolute paths like `C:\`, `D:\`, `/Users/`, or `/home/`).
- **Conceptual / Proposed mode:** verify every actor, subsystem, state, or entity against the user's prompt or spec, mark elements `PROPOSED`, and omit fabricated `path:line` anchors.

### Stage 2: Author diagram source

Read [`references/diagram-types.md`](references/diagram-types.md) for type-to-syntax routing, layout idioms, density ceilings, and Mermaid hygiene rules.
- Use Traditional Chinese titles and labels while preserving exact code identifiers and canonical English terms, unless full English is requested.
- Auto-split oversized `arch` or `deps` targets (> 6 zones or > 20 nodes) into an overview-first **Diagram Suite** (`suite`).

### Stage 3: Render images (only when `.svg` or `.png` requested)

Invoke the detected native CLI renderer (`mmdc`, `d2`, `dot`, or `plantuml`) to emit `.svg` / `.png` files under `--out` (`docs/diagrams/` by default), and verify every output file exists and is non-empty. If no CLI renderer is installed, state what is missing and deliver verified Mermaid Markdown instead.

### Stage 4: Independent Visual Check

- **Default (non-`--draft`):** dispatch a fresh read-only `corn-checker` subagent (never reuse the authoring agent) with [`references/review-checklist.md`](references/review-checklist.md), the Mermaid/Markdown source (plus `.svg`/`.png` paths if rendered), and the Stage 1 grounding map.
  - When `.png` artifacts were rendered, `corn-checker` inspects all four quadrants of each PNG via `read_file` alongside source spot-checks.
  - For Mermaid/SVG-only deliverables, `corn-checker` verifies syntax hygiene, density ceilings, `deps` cycle/direction accuracy, and repo-relative `path:line` spot-checks.
  - On `FAIL`, fix defects and re-verify with a fresh `corn-checker` (max 2 rounds, then report any remaining issues).
- **Under `--draft`:** run a self-check against [`references/review-checklist.md`](references/review-checklist.md) and mark the output as a draft.

### Stage 5: Deliver outputs

- **Single diagram:** emit verified Mermaid inline (and/or write `<out>/<name>.md` when `--out` or file output is requested), accompanied by a compact Markdown evidence table (`path:line`, `? / runtime-bound`, or `PROPOSED`).
- **Diagram Suite (`suite`):** save `docs/diagrams/<topic>/README.md` (or `<out>/README.md`) with the overview diagram, cross-links to per-subsystem views, and the grounded evidence table.
- **Rendered images:** include any CLI-rendered `.svg`/`.png` file paths alongside their source Markdown.
- Report the grounding summary, any `? / runtime-bound` or `PROPOSED` caveats, and the `corn-checker` verdict. Leave unrelated dirty files untouched.
