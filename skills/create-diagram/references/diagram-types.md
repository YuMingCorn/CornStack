# Diagram types and design guidelines

Read this reference during Stage 2 of `/create-diagram` to choose the right output format, layout idiom, density ceiling, and syntax rules.

## 1. Output routing

- **Mermaid Markdown (default):** emit verified Mermaid blocks paired with a grounded `path:line` evidence table for all diagram types (`arch`, `deps`, `flow`, `seq`, `erd`, `state`, `class`, `suite`).
- **Native CLI renderers (on explicit `.svg` / `.png` request):** detect and invoke an already-installed CLI (`mmdc`, `d2`, Graphviz `dot`, or `plantuml`). Do not assume any bundled script or Python runtime exists. If no CLI renderer is installed, report the missing tool and fall back to verified Mermaid Markdown.

## 2. Diagram types and layout idioms

| `--type` | Default Mermaid directive | Optional CLI fit | Recommended layout idiom and ceiling |
|---|---|---|---|
| `arch` | `flowchart TD` / `flowchart LR` | `mmdc`, `d2`, `dot` | **Layered Hub**, **Layered Tiers**, **Asymmetric Bento**, or **Left-to-Right Pipeline** using `subgraph` zones at one C4 abstraction level. Max **4–6 zones**, **15–20 nodes**. |
| `deps` | `flowchart TD` | `mmdc`, `d2`, `dot` | **Layered Tiers.** Strict top-to-bottom dependency direction (`unstable -> stable`); mark circular or reverse-`I` edges explicitly (e.g., `-. cycle .->` and `linkStyle` highlight). Max **4–6 zones**, **15–20 nodes**. |
| `flow` | `flowchart TD` / `flowchart LR` | `mmdc`, `d2`, `dot` | **Decision Flowchart.** Swimlane `subgraph`s, start/end rounded nodes, `{decision}` diamonds (`Yes`/`No` labels), and distinct concurrent `Fork`/`Join` bars. Max **15–20 nodes**, **3–5 swimlanes**. |
| `seq` | `sequenceDiagram` | `mmdc`, `plantuml` | **UML Sequence Diagram.** Participants, activation bars (`+`/`-`), numbered sync (`->>`) vs. async (`-->>`) messages, and `loop`, `alt`, `opt`, or `par` frames. Max **5–7 lifelines**, **15–22 messages**. |
| `erd` | `erDiagram` | `mmdc`, `d2`, `dot` | Relational schemas, domain entities, foreign keys, and cardinality (`\|\|--o{`). Max **8–12 entities**, **5–8 key attributes** each. |
| `state` | `stateDiagram-v2` | `mmdc`, `d2`, `plantuml` | Object lifecycles, workflow states, guards, and error/recovery transitions. Max **8–14 states**, **15–25 transitions**. |
| `class` | `classDiagram` | `mmdc`, `plantuml` | Interfaces, inheritance, composition, and module type contracts. Max **8–12 classes**, key public members only. |
| `suite` | Multiple Mermaid views | `mmdc`, `d2`, `dot`, `plantuml` | **Overview-first Drill-down Suite.** Overview `arch`/`deps` view + per-subsystem detail views + optional `flow`/`seq` views, organized in `README.md` (or linked `.md`/`.svg`/`.png` files). |

### Auto-split into `suite`

If an `arch` or `deps` target exceeds **6 zones** or **20 nodes**, or spans multiple distinct subsystems, do not cram it onto one canvas. Split it into an overview-first **Diagram Suite** (`suite`).

## 3. Syntax and grounding hygiene

- **Quote special labels:** quote Mermaid node labels containing parentheses, brackets, or colons (for example, `id["Service (HTTP API)"]`).
- **Avoid raw HTML:** do not put `<br>`, `<b>`, or other raw HTML tags inside Mermaid node labels when plain quoted text or `\n` works cleanly.
- **Grounded mode evidence:** accompany every diagram with a compact Markdown evidence table mapping key nodes and edges to repo-relative `path:line` references (never local absolute paths such as `C:\`, `D:\`, `/Users/`, or `/home/`). Mark unproven dynamic dispatch as `? / runtime-bound`.
- **Conceptual / Proposed mode:** mark the diagram title or subtitle with `PROPOSED` so readers never mistake unimplemented designs for verified code truth.
