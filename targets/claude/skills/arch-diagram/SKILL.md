---
name: arch-diagram
description: "Turn source code or system specs into human-readable Clean SaaS 4K PNG, lossless SVG, offline interactive HTML Diagram Viewer, and Markdown Diagram Guide deliverables (C4 Architecture, Flowchart, Sequence, or Mermaid fallback) via Preflight guidance, read-only Static Grounding, strict geometry linting, and Independent Visual Check. Use only when the user types /arch-diagram."
argument-hint: "[optional path or topic]"
disable-model-invocation: true
---

# Software Visualization & Diagram Generator

Help humans understand codebases and system designs visually by turning verified source truth into crisp, typo-free **Diagram Artifacts**—lossless `.svg`, 4K `.png`, an offline interactive `.html` **Diagram Viewer**, and Markdown **Diagram Guides** via [`scripts/render_diagram.py`](scripts/render_diagram.py) (or inline Mermaid when text-only output is requested).

## Invocation & Options

Just invoke `/arch-diagram` with zero arguments or describe what you want in plain language:

```text
/arch-diagram
/arch-diagram src/auth
/arch-diagram 畫整體架構圖並附說明頁
/arch-diagram 幫這個 repo 畫完整套件圖
```

By default, `/arch-diagram` automatically picks the best-fitting diagram type for your target and emits three deliverables: lossless `.svg`, 4K `.png`, and a self-contained offline interactive `.html` **Diagram Viewer** (with canvas pan/zoom, search highlighting, `path:line` evidence Inspector Drawer, and a live Light/Dark toggle). For multi-diagram **Diagram Suites**, it also generates a tabbed `index.html` **Diagram Viewer** and a `README.md` **Diagram Guide**; for single diagrams, a `<name>.md` **Diagram Guide** is optional when requested.

Optional natural-language intents and power-user flags:

| Intent / Flag | Default | Effect |
|---|---|---|
| Target path or topic | workspace root / picker | Focuses **Static Grounding** on a folder, module, or design spec. |
| Diagram kind (`--type`) | auto-selected when target is known | `arch` (C4 L1–L3), `flow` (Flowchart), `seq` (Sequence), `suite` (multi-diagram **Diagram Suite**), or `mermaid` (inline Markdown text). |
| Theme (`--theme`) | `light` | Initial canvas palette: `light` (Clean SaaS white) or `dark` (high-contrast obsidian slate). The HTML **Diagram Viewer** supports live switching either way. |
| Output dir (`--out <dir>`) | `docs/diagrams/` | Destination directory for rendered `.svg`, `.png`, `.html`, and `.md` deliverables. |
| Single-diagram guide (`--md`) | off for single; on (`README.md`) for suites | Also generates a `<name>.md` **Diagram Guide** alongside a single diagram. |
| Keep JSON spec (`--save-spec`) | off (scratch/temp) | Saves the JSON **Diagram Spec** to `<out>/specs/<name>.json`. |
| Skip PNG (`--svg-only`) | off | Skips browser PNG rasterization (`--no-png`) and outputs lossless `.svg` + interactive `.html` **Diagram Viewer**. |
| Fast sketch (`--draft`) | off | Skips **Independent Visual Check** (author self-checks and labels output as draft). |

## Workflow

### Stage 0: Preflight (Environment Check, Prep Notice & Conditional Picker)

Before scanning code or drafting a **Diagram Spec**, check prerequisites automatically (never ask the user to check):

1. **Detect runtime capabilities** (graceful degradation ladder):
   - **Tier 1 — Python 3.10+ + Edge/Chrome/Chromium** (or `ARCH_DIAGRAM_BROWSER`): full Clean SaaS **lossless `.svg` + 4K `.png` + offline interactive `.html` Diagram Viewer** via [`scripts/render_diagram.py`](scripts/render_diagram.py) (uses Python stdlib only, zero third-party packages; prefer `uv run --no-project python -I`, fallback `python`). Suites also produce a tabbed `index.html` **Diagram Viewer** and `README.md` **Diagram Guide**; single diagrams add `<name>.md` when requested. Online PNG renders load `Noto Sans TC`; offline renders fall back to system CJK sans-serif fonts.
   - **Tier 2 — Python 3.10+ only (no browser)**: automatically degrade to `--no-png` and emit **lossless `.svg` + offline interactive `.html` Diagram Viewer** (plus suite `index.html` and `README.md` when in suite mode), skipping 4K PNG rasterization and telling the user explicitly.
   - **Tier 3 — No Python 3.10+ available**: automatically degrade to **pure-text `Mermaid`** (zero Python/browser dependencies; emit Markdown Mermaid block or `<out>/<name>.md`) and tell the user explicitly why pure-text mode was chosen.
   - `--type mermaid` always selects pure-text `Mermaid` directly (requires neither Python nor a browser).
2. **State preparations explicitly to the user**:
   - Report detected output mode (`SVG + 4K PNG + HTML Diagram Viewer`, `SVG + HTML Diagram Viewer (no PNG)`, or `Mermaid`),
   - State that the next step is **read-only Static Grounding** (inspecting files only — the target application will **not** be executed),
   - Confirm planned scan scope, output path (`--out`), whether a **Diagram Guide** (`.md`) will be generated, and whether JSON **Diagram Spec** files will be kept in scratch or saved (`--save-spec`).
3. **Diagram Type Selection (Do Not Block When Target Is Known)**:
   - If a target path or topic is given without `--type` (e.g., `/arch-diagram src/auth`), **pick the best-fitting diagram type automatically and proceed** (state the chosen type in your brief prep note so the user can redirect afterward if desired).
   - Only pause with the interactive picker when **neither** target nor diagram type is specified (in headless/autonomous runs, default to `arch` on the workspace root instead of pausing):
     1. **System Overview Architecture** (`C4 L1 Context / L2 Container`)
     2. **Single Module Internals** (`C4 L3 Component`)
     3. **Core Control / Business Flowchart** (`Flowchart`)
     4. **Cross-Module Runtime Sequence** (`Sequence`)
     5. **Full Diagram Suite** (1 Architecture + 1 Flowchart + 1 Sequence + tabbed `index.html` **Diagram Viewer** + `README.md` **Diagram Guide** — best for unfamiliar repos)
     6. **Lightweight Inline Mermaid** (text-only for README / PR diffs)

*Done when*: prerequisites are detected, preparation steps are stated to the user, and target scope + diagram type are settled.

### Stage 1: Static Grounding (Read-Only Codebase Inspection)

Never draw from guesswork and never execute target application code.

- For an existing codebase, dispatch read-only `corn-explore` / `corn-search` subagents to inspect directory layout, entrypoints, `GLOSSARY.md` / architecture docs, dependency manifests, configs, and key call chains (`path:line`).
- Record verified **repo-relative** `path:line` evidence for each subsystem, card, lane, node, participant, step, and connector (`source`), plus any caveats (`notes`), so the **Diagram Viewer** Inspector Drawer and **Diagram Guide** surface real code links without ever embedding local machine absolute paths (`C:\`, `D:\`, `/Users/`, etc.).
- For a proposed design, confirm every subsystem, external actor, and boundary from the user's spec and tag unimplemented nodes as `PROPOSED`.
- Whenever dynamic dispatch, reflection, plugin loading, or external webhooks cannot be proven statically, mark the node or edge `? / runtime-bound` in `notes` and tell the user explicitly — never invent paths.

*Done when*: every subsystem, ownership badge (`自建` / `外部服務` / `開源` / `外部`), branch condition, and inter-module call maps to repo-relative `path:line` evidence (or `PROPOSED` / `? / runtime-bound`).

### Stage 2: Choose Engine, Diagram Kind, Topology & Enforce Density Ceilings

#### Engine Policy
- **Default**: Clean SaaS `.svg` + 4K `.png` + offline interactive `.html` **Diagram Viewer** (and `.md` **Diagram Guide** for suites or when requested) via [`scripts/render_diagram.py`](scripts/render_diagram.py).
- **Mermaid**: use when `--type mermaid` / inline Markdown / PR diff is requested, when **no Python 3.10+ runtime is available** (automatic pure-text fallback from Stage 0), or as the explicit fallback for **State Machine** and **ERD** (simple state machines may also map to `flowchart`; never force `render_diagram.py` to fake ERD or UML state shapes).

#### Match Diagram Kind & Layout Archetype

| What the diagram explains | C4 / UML Scope | `diagram_type` | Recommended Layout Archetype |
|---|---|---|---|
| Whole system with a clear runtime core | C4 L1/L2 (`structural`) | `"architecture"` | **Layered Hub** (top entry bar, highlighted center core flanked by wings, lower support row, bottom storage/CI bar) |
| Strict top-down layered stack | C4 L2/L3 (`structural`) | `"architecture"` | **Layered Tiers** (horizontal bands stacked top-to-bottom) |
| Broad multi-subsystem overview | C4 L1/L2 (`structural`) | `"architecture"` | **Asymmetric Bento** (variable-width zones sized to each subsystem's card count) |
| Data/request processing pipeline | C4 L2/L3 or `behavioral` | `"architecture"` or `"flowchart"` | **Left-to-Right Pipeline** (vertical stage columns or horizontal swimlanes) |
| Branching logic, policy gates, retries | `behavioral` | `"flowchart"` | **Decision Flowchart** (swimlanes + start/end pills + amber decision diamonds + `Yes`/`No` pills + database drums) |
| Multi-module interaction over time | `behavioral` | `"sequence"` | **UML Sequence Diagram** (lifelines + activation bars + numbered sync/async/return messages + `LOOP`/`PAR`/`ALT`/`OPT` frames) |

#### Hard Readability Ceilings (10-Second Human Comprehension)

- **`architecture`**: max **4–6 zones**, **15–20 cards** — keep a single C4 abstraction level per diagram (never mix L1 systems with L3 helper functions).
- **`flowchart`**: max **15–20 nodes**, **3–5 swimlanes** — keep concurrent `Fork`/`Join` distinct from conditional `Branch`/`Merge` diamonds.
- **`sequence`**: max **5–7 lifelines**, **15–22 message steps** — distinguish synchronous vs. asynchronous arrows and group loops/branches in frames.
- If a target exceeds these ceilings, stop cramming and propose splitting into a **Diagram Suite** (overview first, then `zoom in`).

Read [`references/spec-schema.md`](references/spec-schema.md) for the exact JSON schemas, presets, icons, `source`/`notes` evidence fields, multiline `\n` text rules, light/dark themes, and canvas rules (`architecture` defaults to `1920x1080`; `flowchart` and `sequence` default to `height: "auto"`). Populate optional `source` (repo-relative `path:line` strings only — never local absolute paths) and `notes` on zones, cards, connectors, lanes, nodes, edges, participants, and steps so the **Diagram Viewer** and **Diagram Guide** remain grounded. Write titles/subtitles in **Traditional Chinese while preserving exact code identifiers and canonical English terms** (switch to full English only if the user asks). Keep temporary JSON **Diagram Specs** in scratch/temp unless `--save-spec` is set.

*Done when*: the **Diagram Spec** fits within the density ceilings and covers every verified element with explicit clean coordinates or auto-routed anchors.

### Stage 3: Render & Strict Geometry Linting

For `/arch-diagram` outputs, run from the skill directory:

**Single diagram:**

```powershell
uv run --no-project python -I "<skill_dir>/scripts/render_diagram.py" "<spec.json>" --svg "<out.svg>" --png "<out.png>" --html "<out.html>" --scale 2 --strict
```

(Add `--md "<out.md>"` when the user asks for a single-diagram Markdown **Diagram Guide**.)

**Suite mode:**

```powershell
uv run --no-project python -I "<skill_dir>/scripts/render_diagram.py" --suite "<spec1.json>" "<spec2.json>" ... --out-dir "<out_dir>" --scale 2 --strict
```

- If `uv` is unavailable, run `python` directly.
- Under `--svg-only` (or when no browser is detected in Tier 2), omit `--png` and pass `--no-png` (`.svg` and `.html` are still produced).
- Resolve every `[LINT WARNING]` (overflow, text-width/height overflow, overlap, diagonal segment, interior crossing, out-of-bounds label/frame) until `--strict` exits `0`.

*Done when*: `--strict` exits `0` and all expected **Diagram Artifacts**, **Diagram Viewer** (`.html`), and optional/suite **Diagram Guide** (`.md`) files exist on disk (or verified Mermaid markdown is drafted for `--type mermaid`).

### Stage 4: Independent Visual Check (Max 2 Fix Rounds)

- **Default (non-`--draft`)**: dispatch a **fresh read-only `corn-checker`** subagent (never the agent that authored the **Diagram Spec**) with [`references/review-checklist.md`](references/review-checklist.md), the rendered `.png`/`.svg`/`.html`/`.md` paths, and the Stage 1 `path:line` grounding map.
- The `corn-checker` inspects every rendered PNG across all four quadrants with `read_file`, verifies **Diagram Viewer / Guide** integrity (non-empty outputs, repo-relative `source` paths only), spot-checks facts against source code, and returns binary `PASS` or `FAIL`.
- If `FAIL`, fix the **Diagram Spec**, re-render with `--strict`, and dispatch a fresh `corn-checker`. Cap auto-fix loops at **2 rounds**; if round 2 still returns `FAIL`, stop and report the remaining defects to the user.
- **Draft / `--svg-only` / pure-text `Mermaid` (no PNG)**: run a self-check (or factual `corn-checker` against the Mermaid/SVG/HTML source) using [`references/review-checklist.md`](references/review-checklist.md) and clearly note that PNG visual quadrant inspection was skipped.

*Done when*: a fresh `corn-checker` returns `PASS` (or `--draft` self-check completes, or 2 fix rounds are exhausted and surfaced to the user).

### Stage 5: Deliver Outputs Cleanly

- **Single diagram**: save deliverables to `docs/diagrams/<name>.{svg,png,html}` (plus `<name>.md` **Diagram Guide** when requested), or to `--out`.
- **Diagram Suite**: save deliverables to `docs/diagrams/<topic>/` (or `--out`) with per-view `.svg`/`.png`/`.html` files, a tabbed `index.html` (**Diagram Viewer**), and a `README.md` (**Diagram Guide**).
- Keep intermediate JSON **Diagram Specs** in scratch/temp unless `--save-spec` is set (when set, save to `<out>/specs/<name>.json`).
- Report output file paths, grounding summary, any `? / runtime-bound` notes, and the `Independent Visual Check` verdict. Leave unrelated dirty files untouched.
