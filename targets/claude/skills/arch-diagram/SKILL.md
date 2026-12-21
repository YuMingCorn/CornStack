---
name: arch-diagram
description: "Generate SVG, 4K PNG, an offline interactive HTML Diagram Viewer, and Markdown Diagram Guides from source code or system specs. Supports C4 architecture, dependency review, flowchart, sequence, and Mermaid output with adaptive read-only subagent grounding, strict geometry linting, and an independent visual check. Use only when the user types /arch-diagram."
argument-hint: "[optional path or topic]"
disable-model-invocation: true
---

# Software visualization and diagram generator

Generate verified diagrams from source code or system designs. The renderer in [`scripts/render_diagram.py`](scripts/render_diagram.py) outputs lossless `.svg`, 4K `.png`, an offline interactive `.html` Diagram Viewer, and Markdown Diagram Guides. When the user asks for text-only output or when Python is unavailable, emit inline Mermaid instead.

## Invocation and options

Run `/arch-diagram` with no arguments, a target path, or a plain-language request:

```text
/arch-diagram
/arch-diagram src/auth
/arch-diagram 畫整體架構圖並附說明頁
/arch-diagram 幫這個 repo 畫完整套件圖
```

By default, `/arch-diagram` picks the diagram type for the target and creates three files: a lossless `.svg`, a 4K `.png`, and a self-contained offline `.html` Diagram Viewer. The viewer provides canvas pan and zoom, dependency Focus Mode, edge and zone filters, a Guided Tour, search, a Light and Dark toggle, and an Inspector Drawer with `path:line` evidence, Fan-in and Fan-out counts, and cycle markers. Multi-diagram suites also generate a tabbed `index.html` viewer with cross-tab drill-down breadcrumbs and a `README.md` Diagram Guide. Single diagrams add a `<name>.md` Diagram Guide when requested.

Supported intents and flags:

| Intent or flag | Default | Effect |
|---|---|---|
| Target path or topic | Workspace root or picker | Scopes Static Grounding to one folder, module, or design spec. |
| Diagram kind (`--type`) | Auto-selected when target is known | `arch` (C4 L1 to L3), `deps` (layered Dependency review with explicit `from` and `to`, Fan-in and Fan-out counts, and cycle markers), `flow` (Flowchart), `seq` (Sequence), `suite` (multi-diagram Diagram Suite), or `mermaid` (inline Markdown text). |
| Theme (`--theme`) | `light` | Sets the initial canvas palette to `light` or `dark`. The HTML Diagram Viewer switches themes live. |
| Output directory (`--out <dir>`) | `docs/diagrams/` | Sets the destination directory for `.svg`, `.png`, `.html`, and `.md` outputs. |
| Single-diagram guide (`--md`) | Off for single; on (`README.md`) for suites | Writes a `<name>.md` Diagram Guide next to a single diagram. |
| Keep JSON spec (`--save-spec`) | Off (temporary directory) | Saves the JSON Diagram Spec to `<out>/specs/<name>.json`. |
| Skip PNG (`--svg-only`) | Off | Skips browser PNG rasterization (`--no-png`) and writes `.svg` and `.html`. |
| Fast sketch (`--draft`) | Off | Skips Independent Visual Check. The author self-checks and marks the output as a draft. |

## Workflow

### Stage 0: Preflight

Check runtime prerequisites automatically before scanning code or writing a Diagram Spec. Never ask the user to check them.

1. Detect available runtimes and pick the highest supported tier:
   - **Tier 1 (Python 3.10+ and Edge, Chrome, or Chromium, or `ARCH_DIAGRAM_BROWSER`).** Emit `.svg`, 4K `.png`, and the offline `.html` Diagram Viewer through [`scripts/render_diagram.py`](scripts/render_diagram.py). The script uses only the Python standard library. Prefer `uv run --no-project python -I` and fall back to `python`. Suites also emit `index.html` and `README.md`. Online PNG renders load `Noto Sans TC`; offline renders fall back to system CJK sans-serif fonts.
   - **Tier 2 (Python 3.10+ without a browser).** Pass `--no-png` and emit `.svg` and `.html` (plus `index.html` and `README.md` in suite mode). Tell the user that PNG rasterization was skipped.
   - **Tier 3 (no Python 3.10+).** Emit pure-text Mermaid as an inline Markdown block or `<out>/<name>.md`. Tell the user why pure-text mode was chosen.
   - If the user passes `--type mermaid`, emit pure-text Mermaid directly without checking Python or a browser.
2. State your preparation plan to the user before scanning:
   - Report the output mode (`SVG + 4K PNG + HTML Diagram Viewer`, `SVG + HTML Diagram Viewer (no PNG)`, or `Mermaid`).
   - Confirm that Static Grounding is read-only and will not execute the target application.
   - Confirm the scan scope, `--out` path, whether a `.md` Diagram Guide will be generated, and whether JSON Diagram Specs stay temporary or are saved via `--save-spec`.
3. Choose the diagram type without blocking when the target is known:
   - If the user provides a target path or topic without `--type` (such as `/arch-diagram src/auth`), pick the best diagram type and proceed. State the chosen type in your preparation note.
   - If the user specifies neither a target nor a diagram type, pause and offer this picker (in headless or autonomous runs, default to `arch` on the workspace root):
     1. System overview architecture (`C4 L1` Context or `L2` Container)
     2. Architecture dependency review (`--type deps` with explicit `from` and `to`, Fan-in and Fan-out counts, cycle detection, and overview-first drill-down for large repos)
     3. Single module internals (`C4 L3` Component)
     4. Core control or business flowchart (`Flowchart`)
     5. Cross-module runtime sequence (`Sequence`)
     6. Full Diagram Suite (overview, drill-down architecture or dependency views, flowchart, sequence, tabbed `index.html`, and `README.md`)
     7. Lightweight inline Mermaid (text-only for READMEs or pull request diffs)

Stage 0 is complete when prerequisites are detected, preparation details are stated, and the target scope and diagram type are settled.

### Stage 1: Static grounding

Never guess structure and never execute target application code. Dispatch read-only subagents based on target size:

- **Small scope (one folder or up to about 15 source files).** Dispatch one `corn-explore` subagent for directory layout, manifests, Entry Points, `GLOSSARY.md`, and ADRs. Dispatch one `corn-search` subagent for imports, call chains, and boundary crossings with repo-relative `path:line` evidence.
- **Medium or large repo, `--type deps`, or `suite` (two-wave protocol).**
  1. **Wave 1 (topology and boundary map).** Dispatch `corn-explore` to map the directory layout, Entry Points, dependency manifests, `GLOSSARY.md`, architecture docs, and top-level Module boundaries.
  2. **Wave 2 (parallel subsystem deep-dive).** Dispatch parallel `corn-search` subagents, one per subsystem or layer. Require each subagent to return a Module Dependency Manifest with:
     - Owned files and public Entry Points (`path:line`).
     - Inbound and outbound Dependencies with target Module, direction, call style (`sync`, `async`, or `dispatch`), and `path:line`.
     - External services and third-party packages.
     - Dynamic dispatch, reflection, plugin loading, or runtime-wired hooks marked `? / runtime-bound`.
  3. **Pre-render cross-check (for `--type deps` and large suites).** Dispatch one read-only `corn-audit` subagent to check the merged dependency table against real source imports before rendering. Catch ghost edges, missing reverse edges that form cycles, and non-relative `source` paths early.

Record repo-relative `path:line` evidence in `source` and caveats in `notes` for every subsystem, card, lane, node, participant, step, and connector. Never embed local absolute paths such as `C:\`, `D:\`, or `/Users/`. For proposed designs, verify every subsystem, external actor, and boundary from the spec and tag unimplemented nodes as `PROPOSED`. When static analysis cannot prove a dynamic path, mark it `? / runtime-bound` in `notes` and report it to the user.

Stage 1 is complete when every element, ownership badge (`自建`, `外部服務`, `開源`, or `外部`), branch condition, and inter-module Dependency maps to repo-relative `path:line` evidence, `PROPOSED`, or `? / runtime-bound`, and any `--type deps` or large-suite graph passes the pre-render cross-check.

### Stage 2: Engine, topology, and density ceilings

#### Engine policy

- Use [`scripts/render_diagram.py`](scripts/render_diagram.py) by default to produce `.svg`, 4K `.png`, `.html`, and optional `.md` outputs.
- Use Mermaid when the user asks for `--type mermaid`, inline Markdown, or pull request diffs, when Python 3.10+ is unavailable, or when the diagram is a State Machine or ERD. Simple state machines may use `flowchart`. Never force `render_diagram.py` to fake ERD or UML state shapes.

#### Diagram kind and layout archetype

| Goal | C4 or UML scope | `diagram_type` | Recommended layout |
|---|---|---|---|
| Whole system with a central runtime core | C4 L1 or L2 (structural) | `"architecture"` | **Layered Hub.** Top entry bar, highlighted center core flanked by wings, lower support row, and bottom storage or CI bar. |
| Module dependency review (`--type deps`) | C4 L2 or L3 (structural) | `"architecture"` | **Layered Tiers.** Strict top-to-bottom dependency direction, explicit `from` and `to` on every connector, `"style": "cycle"` on circular or violating edges, and `tour` steps. |
| Strict top-down layered stack | C4 L2 or L3 (structural) | `"architecture"` | **Layered Tiers.** Horizontal bands stacked top to bottom. |
| Broad multi-subsystem overview | C4 L1 or L2 (structural) | `"architecture"` | **Asymmetric Bento.** Variable-width zones sized to each subsystem's card count. |
| Data or request processing pipeline | C4 L2, L3, or behavioral | `"architecture"` or `"flowchart"` | **Left-to-Right Pipeline.** Vertical stage columns or horizontal swimlanes. |
| Branching logic, policy gates, or retries | Behavioral | `"flowchart"` | **Decision Flowchart.** Swimlanes, start and end pills, amber decision diamonds, `Yes` and `No` pills, and database drums. |
| Cross-module interaction over time | Behavioral | `"sequence"` | **UML Sequence Diagram.** Lifelines, activation bars, numbered sync, async, and return messages, and `LOOP`, `PAR`, `ALT`, or `OPT` frames. |

#### Readability ceilings

Keep each canvas readable within 10 seconds:

- `architecture`: at most 4 to 6 zones and 15 to 20 cards. Keep one C4 abstraction level per diagram. Never mix L1 systems with L3 helper functions.
- `flowchart`: at most 15 to 20 nodes and 3 to 5 swimlanes. Keep concurrent `Fork` and `Join` distinct from conditional `Branch` and `Merge` diamonds.
- `sequence`: at most 5 to 7 lifelines and 15 to 22 message steps. Distinguish synchronous and asynchronous arrows, and group loops or branches in frames.
- **Overview-first drill-down suite.** If a target exceeds 6 zones or 20 cards, or if `--type deps` spans multiple subsystems, do not cram it onto one canvas. Split it into an overview-first Diagram Suite:
  1. An L1 or L2 overview tab (at most 6 zones and 20 cards) with a `tour` of 3 to 6 steps that walk through the main flow and key dependencies.
  2. Per-subsystem L3 detail tabs linked from overview cards via `"drilldown": "<tab_slug>"`. Reviewers open `index.html`, read the overview first, isolate any node with Focus Mode, and drill into subsystems on demand.

Read [`references/spec-schema.md`](references/spec-schema.md) for JSON schemas, presets, icons, explicit `from` and `to` connectors, the `cycle` line style, `drilldown` links, `tour` steps, `source` and `notes` fields, multiline `\n` text rules, themes, and canvas sizing (`architecture` defaults to `1920x1080`; `flowchart` and `sequence` default to `height: "auto"`). Populate repo-relative `source` paths and `notes` on elements so the Diagram Viewer and Diagram Guide stay grounded. Write titles and subtitles in Traditional Chinese while keeping exact code identifiers and canonical English terms, unless the user asks for full English. Store temporary JSON Diagram Specs in scratch or temp unless `--save-spec` is set.

Stage 2 is complete when the Diagram Spec fits within the density ceilings and covers every verified element with clean coordinates or auto-routed anchors.

### Stage 3: Render and lint

Run [`scripts/render_diagram.py`](scripts/render_diagram.py) from the skill directory.

Single diagram:

```powershell
uv run --no-project python -I "<skill_dir>/scripts/render_diagram.py" "<spec.json>" --svg "<out.svg>" --png "<out.png>" --html "<out.html>" --scale 2 --strict
```

Add `--md "<out.md>"` when the user asks for a single-diagram Markdown Diagram Guide.

Suite mode:

```powershell
uv run --no-project python -I "<skill_dir>/scripts/render_diagram.py" --suite "<spec1.json>" "<spec2.json>" ... --out-dir "<out_dir>" --scale 2 --strict
```

- If `uv` is unavailable, run `python` directly.
- Under `--svg-only` or Tier 2 (no browser), omit `--png` and pass `--no-png`. The script still writes `.svg` and `.html`.
- Fix every `[LINT WARNING]` (overflow, overlap, diagonal segment, interior crossing, out-of-bounds label or frame, invalid `from` or `to`, unknown `tour` target, broken `drilldown`, or absolute `source` path) until `--strict` exits `0`.

Stage 3 is complete when `--strict` exits `0` and all expected `.svg`, `.png`, `.html`, and `.md` files exist on disk, or when verified Mermaid Markdown is ready for `--type mermaid`.

### Stage 4: Independent visual check

- **Default (non-`--draft`).** Dispatch a fresh read-only `corn-checker` subagent. Never reuse the agent that wrote the Diagram Spec. Provide [`references/review-checklist.md`](references/review-checklist.md), the rendered `.png`, `.svg`, `.html`, and `.md` paths, and the Stage 1 `path:line` grounding map.
- The `corn-checker` inspects all four quadrants of every PNG with `read_file`, verifies Diagram Viewer and Guide integrity (non-empty files, repo-relative `source` paths, valid `drilldown` and `tour` targets), spot-checks facts against source code, and returns binary `PASS` or `FAIL`.
- If the verdict is `FAIL`, fix the Diagram Spec, re-render with `--strict`, and dispatch a fresh `corn-checker`. Stop after 2 fix rounds and report any remaining defects to the user.
- **Draft, `--svg-only`, or pure-text Mermaid (no PNG).** Run a self-check or a factual `corn-checker` pass against the Mermaid, SVG, or HTML source using [`references/review-checklist.md`](references/review-checklist.md). State clearly that PNG quadrant inspection was skipped.

Stage 4 is complete when a fresh `corn-checker` returns `PASS`, when a `--draft` self-check finishes, or when 2 fix rounds are exhausted and remaining defects are reported.

### Stage 5: Deliver outputs

- Save a single diagram to `docs/diagrams/<name>.{svg,png,html}` (plus `<name>.md` when requested), or to `--out`.
- Save a Diagram Suite to `docs/diagrams/<topic>/` (or `--out`) with per-view `.svg`, `.png`, and `.html` files, a tabbed `index.html`, and `README.md`.
- Keep intermediate JSON Diagram Specs in scratch or temp unless `--save-spec` is set. When `--save-spec` is set, save them to `<out>/specs/<name>.json`.
- Report the output file paths, a short grounding summary, any `? / runtime-bound` caveats, and the Independent Visual Check verdict. Leave unrelated dirty files untouched.
