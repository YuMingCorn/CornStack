# Independent Visual & Factual Review Checklist

Used by a fresh read-only `corn-checker` during **Independent Visual Check** (Stage 4 of `arch-diagram`). Inspect every rendered PNG with `read_file` across all four quadrants (top-left, top-right, bottom-left, bottom-right) and cross-check claims against source files. Return binary `PASS` or `FAIL`.

## 1. Visual & Geometry Integrity (All 4 Quadrants)

- [ ] **Zero text defects**: no clipped characters, wrapping overflow, truncated badges, or text colliding with card borders, diamonds, header pills, frame headers, or footer legend.
- [ ] **Zero connector collisions**: no arrows or orthogonal segments passing through zone/lane titles, card interiors, pill badges, or adjacent edge labels.
- [ ] **Clear spacing & alignment**: parallel tracks, swimlanes, lifelines, activation bars, and nested frames keep clean gutters and consistent semantic color from source to arrowhead.
- [ ] **Self-explanatory Diagram Key**: footer legend matches every line style, badge, or frame kind actually used on the canvas (zero unexplained colors or symbols).

## 2. Readability Ceiling & Visual Idiom

- [ ] **Within density ceiling** (unless the user explicitly waived it):
  - `architecture`: <= 6 zones and <= 20 cards at a single C4 abstraction level.
  - `flowchart`: <= 20 nodes and <= 5 swimlanes; decision diamonds are not misused for concurrent fork/join.
  - `sequence`: <= 7 lifelines and <= 22 message steps; sync vs. async arrows match actual call semantics.
- [ ] **Language convention**: Traditional Chinese labels preserve exact source identifiers and canonical English terms (or full English if explicitly requested).

## 3. Factual Grounding (Zero Hallucinations)

- [ ] **Spot-check at least 3 key nodes and 3 key edges** directly against the codebase (or user spec for `PROPOSED` diagrams).
- [ ] **No fabricated modules or calls**: every checked component, ownership badge (`自建` / `外部服務` / `開源` / `外部`), and directional edge matches real code.
- [ ] **Honest static boundaries**: dynamic dispatch, reflection, or runtime-wired hooks that cannot be proven statically are explicitly marked `? / runtime-bound` rather than stated as certainty.

## 4. Diagram Viewer, Dependency & Guide Integrity

- [ ] **Repo-relative `source` paths only**: confirm every `source` value in the spec, **Diagram Viewer** (`.html`), and **Diagram Guide** (`.md`) uses repo-relative `path:line` paths with zero local machine absolute paths (`C:\`, `D:\`, `/Users/`, etc.).
- [ ] **Deliverables exist and are non-empty**: when `.html` (**Diagram Viewer** / suite `index.html`) or `.md` (**Diagram Guide** / suite `README.md`) outputs are produced, confirm each file exists on disk and is non-empty.
- [ ] **Dependency & drill-down integrity** (for `--type deps` and **Diagram Suites**): confirm explicit `from`/`to` dependency directions match real imports, any detected circular dependencies are faithfully represented (not silently dropped), and every `drilldown` target or `tour` step resolves to a valid tab/element.

## Verdict Format

Return:
- `VERDICT: PASS` (every checked item clean) or `VERDICT: FAIL`
- Checked artifacts (file paths) and spot-checked `path:line` evidence
- If `FAIL`: numbered list of exact defects (quadrant / element id / factual mismatch) so the author can fix them within the 2-round cap.
