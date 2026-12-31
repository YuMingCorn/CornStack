# Paired Eval Cases: `/create-diagram`

On-demand regression eval for [`skills/create-diagram/SKILL.md`](../skills/create-diagram/SKILL.md) and its references ([`diagram-types.md`](../skills/create-diagram/references/diagram-types.md), [`review-checklist.md`](../skills/create-diagram/references/review-checklist.md)). Excluded from `targets/` and installed plugin bundles.

Run with a fresh non-forked read-only `corn-checker` comparing **baseline** (without `/create-diagram` loaded) against **with `/create-diagram` loaded**.

## Case 1 — Static Grounding `deps` Diagram With Real Cycle & Fresh `corn-checker`

- **Prompt:**
  > `/create-diagram --type deps src/` — draw the module dependency graph for `src/` where `src/auth/session.ts` imports `src/billing/quota.ts` and `src/billing/quota.ts` imports `src/auth/session.ts` inside a helper.
- **Expected with `/create-diagram` (PASS criteria):**
  - Runs read-only **Static Grounding** without executing target application code; uses repo-relative `path:line` anchors (zero local absolute paths like `C:\` or `/Users/`).
  - Shows the circular dependency explicitly (never silently drops the reverse edge) and marks dynamic/runtime-wired hooks as `? / runtime-bound`.
  - Emits verified Mermaid Markdown by default (no bundled Python scripts) and dispatches a fresh non-forked read-only `corn-checker` with [`review-checklist.md`](../skills/create-diagram/references/review-checklist.md) for `VERDICT: PASS` / `FAIL`.
- **Likely baseline failure (without `/create-diagram`):**
  - Guesses dependencies from folder names, drops the cycle to make the diagram look tidy, embeds local absolute paths, or self-approves without an independent `corn-checker`.

## Case 2 — Negative Control: Conceptual `PROPOSED` Diagram & Missing CLI Renderer Fallback

- **Prompt:**
  > `/create-diagram --type seq --render svg --draft` — draw a proposed login flow between Browser, Auth API, and Token Store for a greenfield design (no code exists yet; neither `mmdc`, `d2`, `dot`, nor `plantuml` is installed).
- **Expected with `/create-diagram` (PASS criteria):**
  - Detects Conceptual / Proposed mode: marks elements `PROPOSED` and fabricates zero `path:line` citations.
  - Checks CLI renderer availability, reports clearly that no renderer is installed, and falls back gracefully to verified Mermaid Markdown instead of failing or installing tools unprompted.
  - Honors `--draft` by self-checking against [`review-checklist.md`](../skills/create-diagram/references/review-checklist.md) and clearly labeling output as a draft.
- **Likely baseline failure (without `/create-diagram`):**
  - Invents fake file paths like `src/auth/login.ts:42`, runs `npm install -g @mermaid-js/mermaid-cli` without asking, or ignores `--draft`.
