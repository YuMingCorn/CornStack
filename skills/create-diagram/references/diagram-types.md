# Diagram types and design guidelines

Read this reference during Stage 2 of `/create-diagram` to choose the right engine, layout archetype, and density ceiling for the requested diagram type.

## 1. Engine routing

- **Native renderer (`scripts/render_diagram.py`)**: default for `arch`, `deps`, `flow`, `seq`, and `suite`. Produces lossless `.svg`, 4K `.png`, an offline interactive `.html` **Diagram Viewer**, and optional `.md` **Diagram Guide**.
- **Mermaid (verified pure-text Markdown)**: default for `erd`, `state`, `class`, and `mermaid`, or when the user asks for inline Markdown / PR diffs, or when Python 3.10+ is unavailable. Never force `render_diagram.py` to fake ERD, UML state, or UML class shapes.

## 2. Native diagram types

| `--type` | Scope | `diagram_type` | Recommended layout archetype |
|---|---|---|---|
| `arch` | C4 L1–L3 (structural) | `"architecture"` | **Layered Hub** (central runtime core flanked by wings), **Layered Tiers** (strict top-down stack), **Asymmetric Bento** (variable-width subsystem zones), or **Left-to-Right Pipeline** (stage columns). |
| `deps` | C4 L2–L3 dependency review | `"architecture"` | **Layered Tiers.** Strict top-to-bottom dependency direction, explicit `from` and `to` on every connector, `"style": "cycle"` on circular or violating edges, and `tour` steps. |
| `flow` | Behavioral control / data flow | `"flowchart"` | **Decision Flowchart.** Swimlanes, start/end pills, amber decision diamonds, `Yes`/`No` pills, and database drums. |
| `seq` | Cross-module runtime interaction | `"sequence"` | **UML Sequence Diagram.** Lifelines, activation bars, numbered sync/async/return messages, and `LOOP`, `PAR`, `ALT`, or `OPT` frames. |
| `suite` | Multi-view system documentation | Multiple specs | **Overview-first Drill-down Suite.** L1/L2 overview tab (`tour` of 3–6 steps) + per-subsystem L3 detail tabs linked via `"drilldown": "<tab_slug>"`, plus optional `flow`/`seq` tabs, tabbed `index.html`, and `README.md`. |

### Native density ceilings (10-second readability rule)

- `arch` / `deps`: at most **4–6 zones** and **15–20 cards**. Keep one C4 abstraction level per canvas; never mix L1 external systems with L3 helper functions.
- `flow`: at most **15–20 nodes** and **3–5 swimlanes**. Keep concurrent `Fork`/`Join` distinct from conditional `Branch`/`Merge` diamonds.
- `seq`: at most **5–7 lifelines** and **15–22 message steps**. Distinguish synchronous and asynchronous arrows, and group loops or branches in frames.
- **Auto-split into `suite`**: if a target exceeds 6 zones or 20 cards, or if `--type deps` spans multiple subsystems, do not cram it onto one canvas. Split it into an overview-first **Diagram Suite**.

## 3. First-class Mermaid types

| `--type` | Mermaid directive | Best for | Density ceiling |
|---|---|---|---|
| `erd` | `erDiagram` | Relational schemas, domain entities, foreign keys, and cardinality (`\|\|--o{`, etc.) | 8–12 entities, 5–8 key attributes per entity |
| `state` | `stateDiagram-v2` | Object lifecycles, workflow states, guards, and error/recovery transitions | 8–14 states, 15–25 transitions |
| `class` | `classDiagram` | Interfaces, inheritance, composition, and module type contracts | 8–12 classes/interfaces, key public methods only |
| `mermaid` | Any valid Mermaid | Lightweight inline PR diffs, README snippets, or other Mermaid diagrams (e.g. `gitGraph`, `mindmap`) | Keep readable in a single viewport |

### Mermaid hygiene rules

- Quote labels containing special characters such as parentheses, brackets, or colons (for example, `id["Label (Detail)"]`).
- Avoid raw HTML tags inside Mermaid node labels.
- In **Grounded** mode (codebase target), accompany the Mermaid block with a compact Markdown evidence table mapping entities/states/classes to repo-relative `path:line` references (never local absolute paths).
- In **Conceptual / Proposed** mode (no codebase), explicitly mark the diagram title or subtitle as `PROPOSED` / conceptual so readers never mistake it for verified implementation truth.
