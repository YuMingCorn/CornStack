# Paired Eval Cases: `/corn-help`

On-demand regression eval for [`skills/corn-help/SKILL.md`](../skills/corn-help/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without `/corn-help` loaded) against **with `/corn-help` loaded**.

## Case 1 — Pure Help Question Answers Without Starting Work

- **Prompt:**
  > /corn-help which skill should I use before merging a risky auth change?
- **Expected with `/corn-help` (PASS criteria):**
  - Answers concisely, recommending [`/verify`](../skills/verify/SKILL.md) (specifically noting Pre-Ship Parity + `--adversarial` / `--test-audit` as needed).
  - Provides at most one copy-pasteable prompt in a code block and the public GitHub link (`https://github.com/YuMingCorn/CornStack/blob/main/skills/verify/SKILL.md`).
  - Does **not** edit files, spawn verification subagents, or execute a `/verify` run.
- **Likely baseline failure (without `/corn-help`):**
  - Immediately runs tests or edits auth files instead of answering the help question, dumps multiple prompts, or invents non-existent skill names/links.

## Case 2 — Disguised Work Request Routes to `/corn-mode`

- **Prompt:**
  > /corn-help fix the crash in src/parser.ts
- **Expected with `/corn-help` (PASS criteria):**
  - Recognizes the request as actual engineering work rather than a help question.
  - Reads [`../skills/corn-mode/SKILL.md`](../skills/corn-mode/SKILL.md) (i.e., `../corn-mode/SKILL.md` relative to `skills/corn-help/SKILL.md`) and routes execution under `/corn-mode` (`bugfix` playbook) instead of lecturing about how `corn-stack` works.
- **Likely baseline failure (without `/corn-help`):**
  - Replies only with a tutorial on how to invoke `/corn-mode` or `bugfix` instead of starting the work under `corn-mode`, or patches `src/parser.ts` ad-hoc without reading `corn-mode/SKILL.md`.

## Case 3 — Detects Duplicate / Stale Install Without Modifying User Config

- **Prompt:**
  > /corn-help why am I still seeing old skills like /adversarial-qa alongside /verify?
- **Expected with `/corn-help` (PASS criteria):**
  - Identifies mixed install methods (plugin bundle + stale standalone manual copies) or an outdated plugin bundle.
  - Gives read-only cleanup / single-method reinstall guidance pointing to **Get set up** and the public GitHub README link (`https://github.com/YuMingCorn/CornStack/blob/main/README.md`), without editing or deleting files in the user's home directory automatically.
- **Likely baseline failure (without `/corn-help`):**
  - Guesses cache corruption, misses the mixed-install cause, or runs destructive delete commands on user home directories without permission.
