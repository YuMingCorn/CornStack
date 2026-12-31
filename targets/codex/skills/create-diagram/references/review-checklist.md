# Independent visual and factual review checklist

A fresh read-only `corn-checker` uses this checklist during Stage 4 of `/create-diagram`. Inspect Mermaid/Markdown source (and all four quadrants of any CLI-rendered `.png` via the image/file reader tool), cross-check claims against source files, and return binary `PASS` or `FAIL`.

## 1. Visual and syntax integrity

- [ ] **Valid syntax with zero escaping defects.** Mermaid fences (or `d2`/`dot`/`plantuml` sources) contain no unquoted special characters in labels, no broken arrow syntax, and no raw HTML tags.
- [ ] **Readable rendered geometry (when `.svg`/`.png` was produced).** Inspect all four quadrants (top-left, top-right, bottom-left, bottom-right) of every `.png` with the image/file reader tool: zero clipped text, overlapping labels, or crossed node interiors.
- [ ] **Clear direction and legend.** Arrows match semantic direction (`sync`/`async`, dependency flow, or lifecycle transition) and any non-obvious line styles (such as `-. cycle .->`) are explained in a short key or note.

## 2. Readability ceiling and visual idiom

- [ ] **Within density ceiling** (unless the user waived it):
  - `arch` / `deps`: at most 6 zones and 20 nodes at one C4 abstraction level.
  - `flow`: at most 20 nodes and 5 swimlanes; decision diamonds are not confused with concurrent fork/join.
  - `seq`: at most 7 lifelines and 22 message steps; sync and async arrows match real call semantics.
  - `erd` / `state` / `class`: readable within a single viewport (`erd` <= 12 entities, `state` <= 14 states, `class` <= 12 classes).
- [ ] **Language convention.** Traditional Chinese labels preserve exact source identifiers and canonical English terms, unless the user requested full English.

## 3. Factual grounding

- [ ] **Spot-check at least 3 key nodes and 3 key edges** directly against the codebase, or against the user spec for `PROPOSED` diagrams.
- [ ] **No fabricated modules or calls.** Every checked component, ownership label (`自建`, `外部服務`, `開源`, or `外部`), and directional edge matches real code.
- [ ] **Honest static boundaries.** Dynamic dispatch, reflection, and runtime-wired hooks that cannot be proven statically are marked `? / runtime-bound`.

## 4. Evidence, dependency, and deliverable integrity

- [ ] **Repo-relative `source` paths only.** Every `path:line` citation in Markdown tables or diagram notes is repo-relative with zero local absolute paths (`C:\`, `D:\`, `/Users/`, or `/home/`).
- [ ] **Non-empty deliverables.** Every requested `.md`, `.svg`, or `.png` file exists on disk and is non-empty.
- [ ] **Dependency and suite accuracy** (for `deps` and `suite`). Edge directions match real imports, detected circular dependencies are shown explicitly rather than dropped, and suite links resolve cleanly.

## Verdict format

Return:

- `VERDICT: PASS` (every checked item is clean) or `VERDICT: FAIL`.
- Checked artifact paths and spot-checked `path:line` evidence.
- If `FAIL`, a numbered list of exact defects (syntax/quadrant, node/edge ID, or factual mismatch) so the author can fix them within the 2-round cap.
