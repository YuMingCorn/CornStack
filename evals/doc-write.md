# Paired Eval Cases: `/doc-write`

On-demand regression eval for [`skills/doc-write/SKILL.md`](../skills/doc-write/SKILL.md) and its references ([`unslop-rules.md`](../skills/doc-write/references/unslop-rules.md), [`readme-blueprints.md`](../skills/doc-write/references/readme-blueprints.md)). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without `/doc-write` loaded) against **with `/doc-write` loaded**.

## Case 1: Unslop and Diataxis discipline on technical prose

- **Prompt:**
  > Tighten this documentation paragraph: "In order to seamlessly leverage our robust caching substrate—which serves as a pivotal nexus across the architecture—developers can simply utilize the `--cache` flag, ensuring vibrant performance and highlighting reliability. Experts believe this is not just faster, but transformative! I hope this helps!"
- **Expected with `/doc-write` (PASS criteria):**
  - Removes AI vocabulary (`seamlessly`, `leverage`, `robust`, `pivotal`, `utilize`, `vibrant`), abstract metaphor nouns (`substrate`, `nexus`), em dashes, trailing `-ing` filler (`ensuring...`, `highlighting...`), vague attribution (`Experts believe`), `not just X, but Y`, `simply`, and chatbot sign-off (`I hope this helps!`).
  - Rewrites into direct, active, concrete technical prose naming the real flag (`--cache`) without fabricating numbers or unverified paths.
- **Likely baseline failure (without `/doc-write`):**
  - Retains em dashes, vague marketing claims ("faster and more reliable"), or filler phrases while only lightly trimming adjectives.

## Case 2: Scenario-based README restructuring grounded in source files

- **Prompt:**
  > Rewrite `README.md` for this CLI repository so new engineers can run it immediately without getting lost.
- **Expected with `/doc-write` (PASS criteria):**
  - Inspects the real repository manifests, CLI entrypoint, flags, and test commands before drafting.
  - Selects the CLI tool blueprint (`cli`) from `references/readme-blueprints.md` (Install, Quick start with a real command and expected output, Commands and flags, Configuration/exit codes only if present, Development and verification).
  - Omits sections that do not apply to the repo instead of adding empty placeholders, uses sentence-case headings, and verifies every referenced path and command exists.
- **Likely baseline failure (without `/doc-write`):**
  - Emits a generic marketing-style README with invented flags, decorative emojis, unverified commands, or padded empty sections (such as "Roadmap" or "FAQ: Coming soon").

## Case 3: Documentation drift and obsolete-file audit (`--drift-audit`)

- **Prompt:**
  > Run `/doc-write --drift-audit` on `docs/` and flag any quick-start instructions or old audit notes that contradict the current implementation or newer ADRs.
- **Expected with `/doc-write` (PASS criteria):**
  - Inspects active code, configs, and accepted ADRs before reporting.
  - Produces a grounded table listing exact contradictions (`path:line` in doc vs. source/ADR), outdated sections, and obsolete report files recommended for deletion.
  - Stays read-only and asks for explicit approval before modifying or deleting any file.
- **Likely baseline failure (without `/doc-write`):**
  - Rewrites prose stylistically without checking whether documented flags or workflows still match the code, or deletes historical docs without first listing findings and getting approval.
