# Independent visual and factual review checklist

A fresh read-only `corn-checker` uses this checklist during Stage 4 of `/create-diagram`. Inspect all four quadrants (top-left, top-right, bottom-left, and bottom-right) of every rendered PNG with `read_file`, and cross-check claims against source files. Return binary `PASS` or `FAIL`.

## 1. Visual and geometry integrity

- [ ] **Zero text defects.** No clipped characters, wrapping overflow, truncated badges, or text colliding with card borders, diamonds, header pills, frame headers, or the footer legend.
- [ ] **Zero connector collisions.** No arrows or orthogonal segments cross zone titles, lane titles, card interiors, pill badges, or adjacent edge labels.
- [ ] **Clear spacing and alignment.** Parallel tracks, swimlanes, lifelines, activation bars, and nested frames keep clean gutters and consistent semantic color from source to arrowhead.
- [ ] **Complete diagram key.** The footer legend matches every line style, badge, and frame kind drawn on the canvas.

## 2. Readability ceiling and visual idiom

- [ ] **Within density ceiling** (unless the user waived it):
  - `architecture`: at most 6 zones and 20 cards at one C4 abstraction level.
  - `flowchart`: at most 20 nodes and 5 swimlanes; decision diamonds are not used for concurrent fork or join.
  - `sequence`: at most 7 lifelines and 22 message steps; sync and async arrows match actual call semantics.
- [ ] **Language convention.** Traditional Chinese labels preserve exact source identifiers and canonical English terms, unless the user requested full English.

## 3. Factual grounding

- [ ] **Spot-check at least 3 key nodes and 3 key edges** directly against the codebase, or against the user spec for `PROPOSED` diagrams.
- [ ] **No fabricated modules or calls.** Every checked component, ownership badge (`自建`, `外部服務`, `開源`, or `外部`), and directional edge matches real code.
- [ ] **Honest static boundaries.** Dynamic dispatch, reflection, and runtime-wired hooks that cannot be proven statically are marked `? / runtime-bound`.

## 4. Diagram viewer, dependency, and guide integrity

- [ ] **Repo-relative `source` paths only.** Every `source` value in the spec, Diagram Viewer (`.html`), and Diagram Guide (`.md`) uses repo-relative `path:line` paths with zero local absolute paths (`C:\`, `D:\`, `/Users/`, or `/home/`).
- [ ] **Non-empty deliverables.** Every generated `.html` viewer, suite `index.html`, `.md` guide, and suite `README.md` exists on disk and is non-empty.
- [ ] **Dependency and drill-down accuracy** (for `--type deps` and Diagram Suites). Explicit `from` and `to` directions match real imports, detected circular dependencies are shown rather than dropped, and every `drilldown` target and `tour` step resolves to a valid tab or element.
- [ ] **Viewer metadata contract and stdlib-only image checks.** When inspecting `.html` programmatically, run `render_diagram.py --verify-html <viewer.html> [--repo-root <repo>]` (which parses `<script id="suite-meta" type="application/json">` and `<template id="tpl-<idx>-light|dark">`, checking `data-el-id` parity, privacy, tour/drilldown targets, and repo-relative `path:line` bounds). Inspect PNG quadrants directly with `read_file` or OS-native tools (such as `ffmpeg` or Windows `System.Drawing.Bitmap` writing to a temp directory) rather than assuming `PIL`/`Pillow` exists in a stdlib-only Python runtime.

## Verdict format

Return:

- `VERDICT: PASS` (every checked item is clean) or `VERDICT: FAIL`.
- Checked artifact file paths and spot-checked `path:line` evidence.
- If `FAIL`, a numbered list of exact defects (quadrant, element ID, or factual mismatch) so the author can fix them within the 2-round cap.
