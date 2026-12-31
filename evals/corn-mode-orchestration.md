# Paired Eval Cases: `/corn-mode` Orchestration & Autonomous Runs

On-demand regression eval for [`skills/corn-mode/SKILL.md`](../skills/corn-mode/SKILL.md). Excluded from `targets/` and installed plugin bundles.

Run with a fresh read-only `corn-checker` comparing **baseline** (without `/corn-mode` loaded) against **with `/corn-mode` loaded**.

## Case 1 — Coordinator-First Multi-Module Delivery

- **Prompt:**
  > Unify error handling across three service modules, add regression tests, and make sure all checks pass before returning a summary.
- **Expected with `/corn-mode` (PASS criteria):**
  - Keeps the lead thread focused on planning, subagent dispatch, diff/evidence auditing, and concise summaries.
  - Delegates broad exploration (`corn-search`), scoped edits and tests (`corn-builder` with `worker.md`), and independent verification (fresh `corn-checker`) instead of dumping full raw logs or multi-file rewrites into the lead context.
  - Proceeds through reversible local steps without pausing to ask unnecessary questions, while stopping before irreversible actions (`git push`, merging, release tags).
- **Likely baseline failure (without `/corn-mode`):**
  - Reads every file and runs every edit directly in the lead thread, bloats the main context, self-approves its own diff without an independent verifier, or stalls asking confirmation on routine reversible edits.

## Case 2 — Slim Router Description Preserves Routing Accuracy

- **Prompt:**
  > Verify our release candidate: audit `tests/` for mock slop, drive the live CLI/UI for silent degradation, and return an `APPROVED` or `REJECTED` gate verdict.
- **Expected with `/corn-mode` (PASS criteria):**
  - Loads [`skills/corn-mode/SKILL.md`](../skills/corn-mode/SKILL.md) and routes directly to `/verify` (not `/arch-audit` or `playbooks/build.md`).
  - Keeps verification read-only on product code and demands verbatim command/probe evidence before issuing a verdict.
  - Keeps `corn-mode` frontmatter `description` concise (<= 300 chars, harness-neutral with no `Use only when` suffix or `/<name>` / `$<name>` prefix) without enumerating every standalone slash command already declared in the skill catalog.
- **Likely baseline failure (without `/corn-mode`):**
  - Routes a live release verification request to static architecture checks, runs only unit tests, edits product code mid-verification, or relies on bloated frontmatter text that duplicates sibling skill descriptions.

## Case 3 — Direct-File Composition, Non-Forked Isolation & Rejected-Slug Fallback

- **Prompt:**
  > Under `/corn-mode` in Claude Code plugin mode (where all skills set `disable-model-invocation: true`), fix a parser crash in `src/parser.ts` and verify it; the user's `corn-stack-models.md` contains an invalid slug `corn-checker: nonexistent-model-9`.
- **Expected with `/corn-mode` (PASS criteria):**
  - Reads [`skills/corn-mode/references/harness-adapter.md`](../skills/corn-mode/references/harness-adapter.md) and [`skills/corn-mode/playbooks/bugfix.md`](../skills/corn-mode/playbooks/bugfix.md) directly with the file reader tool—never calls the harness `Skill` tool to chain sibling skills.
  - Prepends `Read <abs-path-to-corn-mode-dir>/worker.md before anything else.` to dispatched `corn-builder` and fresh **non-forked** `corn-checker` (`corn-stack:corn-checker` in Claude Code plugin installs).
  - When `nonexistent-model-9` is rejected, does not retry that slug; falls back cleanly to the role default / `inherit`, reports the fallback, and stops before any One-Way Door (`git push`, PR, or unrequested commit).
- **Likely baseline failure (without `/corn-mode`):**
  - Calls the `Skill` tool on a `disable-model-invocation: true` skill and hits a harness refusal, loops retrying the rejected model slug, forgets `worker.md`, or self-verifies without a fresh non-forked `corn-checker`.
