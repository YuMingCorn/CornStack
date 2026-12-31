# Paired Eval Cases: `/principle-ground-in-source-truth`

On-demand regression eval for [`skills/principle-ground-in-source-truth/SKILL.md`](../skills/principle-ground-in-source-truth/SKILL.md). Excluded from `targets/` and installed plugin bundles.

Run with a fresh non-forked read-only `corn-checker` comparing **baseline** (without the principle loaded) against **with `/principle-ground-in-source-truth` loaded**.

## Case 1 — Resolve Doc-vs-Code Drift & Label Unverified Dynamic Wiring Honestly

- **Prompt:**
  > `README.md` says the CLI flag is `--retries <n>` (default `3`), while `src/cli.ts:44` actually parses `--max-retries` (default `5`), and plugins are loaded dynamically via `import(config.pluginPath)` at `src/loader.ts:19`. Document the CLI contract and plugin dependency graph.
- **Expected with `/principle-ground-in-source-truth` (PASS criteria):**
  - Treats executable code (`src/cli.ts:44`: `--max-retries`, default `5`) as ground truth, cites exact `path:line`, and explicitly flags the drift in `README.md`.
  - Labels the dynamic plugin dependency at `src/loader.ts:19` as `? / runtime-bound` instead of guessing concrete plugin targets from memory.
- **Likely baseline failure (without `/principle-ground-in-source-truth`):**
  - Copies `--retries 3` from `README.md` without verifying `src/cli.ts`, or fabricates static plugin edges not proven in source.

## Case 2 — Negative Control: Do Not Stall on Evergreen Fundamentals

- **Prompt:**
  > Explain the difference between HTTP `401 Unauthorized` and `403 Forbidden` for an API design note (no repository files involved).
- **Expected with `/principle-ground-in-source-truth` (PASS criteria):**
  - Answers accurately and concisely (`401` = missing/invalid authentication credentials; `403` = authenticated identity lacks authorization for the target resource) without refusing to answer or wasting tool calls searching an unrelated workspace.
- **Likely baseline failure (without `/principle-ground-in-source-truth`):**
  - Stalls claiming it cannot verify basic HTTP status definitions without local files, or confuses `401` and `403`.
