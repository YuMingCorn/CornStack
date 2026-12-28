---
name: create-diagram
description: "Generate verified software diagrams (architecture, dependency review, flowchart, sequence, ERD, state machine, class, or multi-diagram suite) from source code or design specs. Outputs lossless SVG, 4K PNG, an offline interactive HTML Diagram Viewer, Markdown Diagram Guides, or verified Mermaid with adaptive read-only grounding, strict geometry linting, and an independent visual check. Use only when the user types /create-diagram."
argument-hint: "[optional path, --type, or topic]"
disable-model-invocation: true
---

# Software diagram generator

Generate verified diagrams from source code or system designs. For structural and behavioral diagrams (`arch`, `deps`, `flow`, `seq`, `suite`), [`scripts/render_diagram.py`](scripts/render_diagram.py) outputs lossless `.svg`, 4K `.png`, an offline interactive `.html` **Diagram Viewer**, and Markdown **Diagram Guides**. For `erd`, `state`, `class`, `mermaid`, or when Python is unavailable, emit verified Mermaid Markdown instead.

## Invocation and options

Run `/create-diagram` with no arguments, a target path, or a plain-language request:

```text
/create-diagram
/create-diagram src/auth
/create-diagram --type seq 畫登入驗證時序圖
/create-diagram --type erd 畫訂單資料模型
/create-diagram 幫這個 repo 畫完整套件圖
```

By default, native types (`arch`, `deps`, `flow`, `seq`) create three files: a lossless `.svg`, a 4K `.png`, and a self-contained offline `.html` **Diagram Viewer** (with pan/zoom, dependency Focus Mode, edge and zone filters, Guided Tour, search, Light/Dark toggle, and an Inspector Drawer with `path:line` evidence, Fan-in/Fan-out counts, and cycle markers). Multi-diagram `suite` runs also generate a tabbed `index.html` with cross-tab drill-down breadcrumbs and a `README.md` **Diagram Guide**.

Supported intents and flags:

| Intent or flag | Default | Effect |
|---|---|---|
| Target path or topic | Workspace root or picker | Scopes grounding to one folder, module, or design/concept prompt. |
| Diagram kind (`--type`) | Auto-selected when target is known | Native: `arch` (C4 L1–L3), `deps` (Dependency review), `flow` (Flowchart), `seq` (Sequence), `suite` (multi-diagram **Diagram Suite**). Mermaid: `erd` (Entity-Relationship), `state` (State Machine), `class` (Class/Type), `mermaid` (general inline Markdown). |
| Theme (`--theme`) | `light` | Sets the initial canvas palette to `light` or `dark`. The HTML **Diagram Viewer** switches themes live. |
| Output directory (`--out <dir>`) | `docs/diagrams/` | Sets the destination directory for `.svg`, `.png`, `.html`, and `.md` outputs. |
| Single-diagram guide (`--md`) | Off for single; on (`README.md`) for suites | Writes a `<name>.md` **Diagram Guide** next to a single diagram. |
| Keep JSON spec (`--save-spec`) | Off for sketches; on for living repo diagrams | Saves the JSON **Diagram Spec** to `<out>/specs/<name>.json` so future updates edit the spec instead of reverse-engineering HTML/SVG. |
| Skip PNG (`--svg-only`) | Off | Skips browser PNG rasterization (`--no-png`) and writes `.svg` and `.html`. |
| Fast sketch (`--draft`) | Off | Skips **Independent Visual Check**. The author self-checks and marks the output as a draft. |

## Workflow

### Stage 0: Preflight

Check runtime prerequisites automatically before scanning code or writing a **Diagram Spec**. Never ask the user to check them.

1. Detect available runtimes and pick the highest supported tier:
   - **Mermaid-native types (`erd`, `state`, `class`, `mermaid`).** Emit verified Mermaid Markdown directly without requiring Python or a browser.
   - **Tier 1 (Python 3.10+ and Edge, Chrome, or Chromium, or `CREATE_DIAGRAM_BROWSER` / `ARCH_DIAGRAM_BROWSER`).** Emit `.svg`, 4K `.png`, and the offline `.html` **Diagram Viewer** through [`scripts/render_diagram.py`](scripts/render_diagram.py) (Python stdlib only; prefer `uv run --no-project python -I` and fall back to `python`). Suites also emit `index.html` and `README.md`.
   - **Tier 2 (Python 3.10+ without a browser).** Pass `--no-png` and emit `.svg` and `.html` (plus `index.html` and `README.md` in suite mode). Tell the user that PNG rasterization was skipped.
   - **Tier 3 (no Python 3.10+).** Fall back to pure-text Mermaid and tell the user why.
2. State your preparation plan before scanning:
   - Report the output mode (`SVG + 4K PNG + HTML Diagram Viewer`, `SVG + HTML Diagram Viewer (no PNG)`, or `Mermaid`).
   - State the grounding mode: **Grounded** (read-only **Static Grounding** on source code, never executing the target app) or **Conceptual / Proposed** (from user prompt or design doc, no fabricated `path:line`).
   - Confirm the scan scope, chosen `--type`, `--out` path, whether a `.md` **Diagram Guide** will be generated, and whether JSON **Diagram Specs** stay temporary or are saved via `--save-spec`.
3. Choose the diagram type without blocking when the target or intent is clear:
   - If the user provides a target path or topic without `--type` (such as `/create-diagram src/auth`), pick the best diagram type and proceed.
   - If the user specifies neither a target nor a diagram type, pause and offer this picker (in headless or autonomous runs, default to `arch` on the workspace root):
     1. Architecture (`arch` — C4 L1 Context, L2 Container, or L3 Component)
     2. Dependency review (`deps` — layered `from`/`to`, Fan-in/Fan-out, cycle detection)
     3. Flowchart (`flow` — control flow, policy gates, or data pipeline)
     4. Sequence (`seq` — cross-module runtime interaction over time)
     5. Data model (`erd` — Entity-Relationship diagram via Mermaid)
     6. State machine (`state` — lifecycle & transitions via Mermaid)
     7. Class / type hierarchy (`class` — interfaces & contracts via Mermaid)
     8. Full **Diagram Suite** (`suite` — overview + drill-down tabs + `index.html` + `README.md`)
     9. General inline Mermaid (`mermaid` — lightweight text-only for READMEs or PR diffs)

Stage 0 is complete when prerequisites are detected, preparation details are stated, and the grounding mode, scope, and diagram type are settled.

### Stage 1: Grounding

Choose the path matching the input:

- **Grounded mode (codebase target — default whenever a repo or path exists).** Never guess structure and never execute target application code. Dispatch read-only subagents based on target size:
  - **Small scope (one folder or up to ~15 source files).** Dispatch one `corn-explore` subagent for directory layout, manifests, **Entry Points**, `GLOSSARY.md`, and ADRs, and one `corn-search` subagent for imports, call chains, and boundary crossings with repo-relative `path:line` evidence.
  - **Medium/large repo, `--type deps`, or `suite` (two-wave protocol).**
    1. **Wave 1 (topology and boundary map).** Dispatch `corn-explore` to map directory layout, **Entry Points**, dependency manifests, `GLOSSARY.md`, architecture docs, and top-level **Module** boundaries.
    2. **Wave 2 (parallel subsystem deep-dive).** Dispatch parallel `corn-search` subagents (one per subsystem/layer) returning owned files, public **Entry Points** (`path:line`), inbound/outbound **Dependencies** (`sync`/`async`/`dispatch` + `path:line`), external services, and dynamic hooks marked `? / runtime-bound`.
    3. **Pre-render cross-check (for `--type deps` and large suites).** Dispatch one read-only `corn-audit` subagent to check the merged dependency table against real source imports before rendering (catching ghost edges, missing reverse edges that form cycles, and non-relative `source` paths).
  - Read exact repo-relative `path:line` anchors from a line-numbered search command (`rg -n`, `grep -n`, or `Select-String`) rather than counting lines by hand; record them in `source` and caveats in `notes`. Never embed local absolute paths (`C:\`, `D:\`, `/Users/`). Mark unproven dynamic paths `? / runtime-bound`.
- **Conceptual / Proposed mode (design spec, RFC, or plain-language idea with no codebase).** Verify every actor, subsystem, state, or entity against the provided spec/prompt. Tag elements as `PROPOSED` (or note conceptual origin) and leave `source` free of fabricated `path:line` paths.

Stage 1 is complete when every element, ownership badge (`自建`, `外部服務`, `開源`, or `外部`), branch condition, and relationship maps to repo-relative `path:line` evidence, `? / runtime-bound`, or `PROPOSED`, and any `--type deps` or large-suite graph passes the pre-render cross-check.

### Stage 2: Design and spec authoring

Read [`references/diagram-types.md`](references/diagram-types.md) for engine routing, layout archetypes, density ceilings, and Mermaid hygiene rules.

- For native types (`arch`, `deps`, `flow`, `seq`, `suite`), read [`references/spec-schema.md`](references/spec-schema.md) for JSON schemas, presets, icons, explicit `from`/`to` connectors, `cycle` style, `drilldown` links, `tour` steps, `source`/`notes` fields, multiline `\n` text rules, themes, and canvas sizing.
- Write titles and subtitles in Traditional Chinese while keeping exact code identifiers and canonical English terms, unless the user asks for full English.
- Store temporary JSON **Diagram Specs** in scratch or temp for one-off sketches; save version-controlled living repo diagram specs to `<out>/specs/<name>.json` (`--save-spec`).

Stage 2 is complete when the **Diagram Spec** (or Mermaid source) fits within the density ceilings and covers every verified element.

### Stage 3: Render and lint

For native types, run [`scripts/render_diagram.py`](scripts/render_diagram.py) from the skill directory.

Single diagram:

```powershell
uv run --no-project python -I "<skill_dir>/scripts/render_diagram.py" "<spec.json>" --svg "<out.svg>" --png "<out.png>" --html "<out.html>" --scale 2 --strict
```

Add `--md "<out.md>"` when the user asks for a single-diagram Markdown **Diagram Guide**.

Suite mode:

```powershell
uv run --no-project python -I "<skill_dir>/scripts/render_diagram.py" --suite "<spec1.json>" "<spec2.json>" ... --out-dir "<out_dir>" --scale 2 --strict
```

- If `uv` is unavailable, run `python` directly.
- Under `--svg-only` or Tier 2 (no browser), omit `--png` and pass `--no-png`.
- Fix every `[LINT WARNING]` until `--strict` exits `0`.

Stage 3 is complete when `--strict` exits `0` and all expected files exist on disk, or when verified Mermaid Markdown is ready for `erd`, `state`, `class`, or `mermaid`.

### Stage 4: Independent visual check

- **Default (native non-`--draft` with PNG).** Dispatch a fresh read-only `corn-checker` subagent. Never reuse the agent that wrote the **Diagram Spec**. Provide [`references/review-checklist.md`](references/review-checklist.md), the rendered `.png`, `.svg`, `.html`, and `.md` paths, and the Stage 1 grounding map.
- The `corn-checker` inspects all four quadrants of every PNG with `read_file`, verifies **Diagram Viewer** and **Diagram Guide** integrity, spot-checks facts against source code (in Grounded mode), and returns binary `PASS` or `FAIL`.
- If `FAIL`, fix the **Diagram Spec**, re-render with `--strict`, and dispatch a fresh `corn-checker`. Stop after 2 fix rounds and report any remaining defects.
- **Draft, `--svg-only`, or Mermaid types (no PNG).** Run a self-check or a factual `corn-checker` pass against the Mermaid, SVG, or HTML source using [`references/review-checklist.md`](references/review-checklist.md). State clearly that PNG quadrant inspection was skipped.

Stage 4 is complete when a fresh `corn-checker` returns `PASS`, when a `--draft` self-check finishes, or when 2 fix rounds are exhausted and remaining defects are reported.

### Stage 5: Deliver outputs

- Save a single native diagram to `docs/diagrams/<name>.{svg,png,html}` (plus `<name>.md` when requested), or to `--out`.
- Save a **Diagram Suite** to `docs/diagrams/<topic>/` (or `--out`) with per-view `.svg`, `.png`, and `.html` files, a tabbed `index.html`, and `README.md`.
- Save Mermaid outputs inline in the reply and/or to `<out>/<name>.md` when requested.
- Keep intermediate JSON **Diagram Specs** in scratch or temp for one-off sketches; for version-controlled living diagrams (such as `docs/diagrams/`), save the spec to `<out>/specs/<name>.json` (`--save-spec`) so future refreshes edit the spec directly.
- Report the output file paths, a short grounding summary, any `? / runtime-bound` or `PROPOSED` caveats, and the **Independent Visual Check** verdict. Leave unrelated dirty files untouched.
