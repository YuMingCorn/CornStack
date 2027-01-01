---
name: corn-help
description: "Guides users through corn-stack setup, corn-mode orchestration, and picking the right skill, playbook, or principle for a task."
argument-hint: "[optional question about setup, /corn-mode, skills, or troubleshooting]"
disable-model-invocation: true
---

# Corn Help

Answer the user's question about `corn-stack`, hand them a prompt they can send, and link the file the answer came from. **For a help question, do not start the work**: a `corn-stack` run spends real tokens and edits files, so let the user send the prompt.

A message asking for actual work (for example, "use corn-stack to fix this bug") is not a help question: read [`../corn-mode/SKILL.md`](../corn-mode/SKILL.md) directly and execute under it. Read any routed file before quoting it, and give the user the public GitHub link `https://github.com/YuMingCorn/CornStack/blob/main/<path>`. Reply in the user's language (default Traditional Chinese when asked in Chinese, English when asked in English).

## Find Out What They Need

Infer the need from the message and conversation. If unclear, ask one multiple-choice question (`ask_question` or the harness structured picker when available) with these 5 choices, then load only the matching reference:

- **Get set up** -> read [`references/setup-and-troubleshooting.md`](references/setup-and-troubleshooting.md)
- **Start a task with `/corn-mode`** -> explain routing + Two-Way/One-Way Doors and read [`references/prompting.md`](references/prompting.md)
- **Pick a skill for a situation** -> use **Pick a skill** and **Playbooks and principles** below
- **Fix a run that went wrong** -> read [`references/setup-and-troubleshooting.md`](references/setup-and-troubleshooting.md) and [`references/prompting.md`](references/prompting.md)
- **Make `corn-stack` my own** -> read [`references/setup-and-troubleshooting.md`](references/setup-and-troubleshooting.md)

Check live workspace/user state and mention it only when relevant:
- **Missing model config** (`~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md`): all 7 `corn-*` roles inherit the session model until [`/setup-corn-stack`](../setup-corn-stack/SKILL.md) runs. Offer **Now** vs **Later** at most once per chat when relevant.
- **No project-local `verify-*/` skill** under `.agents/skills/`, `.claude/skills/`, `.cursor/skills/`, or `.pi/skills/`: mention `/verify --dogfood --init` when asking about proving user flows.
- **No structural guard config** (`sgconfig.yml` or repo linter rule suite): mention [`/structural-guard`](../structural-guard/SKILL.md) when asking how to block recurring mistakes.
- **Duplicate or stale install:** if both a plugin bundle and standalone manual copies (containing `corn-mode` or retired skills) exist—or a local `corn-stack` checkout differs in version or file content from the installed plugin—warn once (read-only; never delete user files) and point to **Get set up** in [`references/setup-and-troubleshooting.md`](references/setup-and-troubleshooting.md) and [README.md](https://github.com/YuMingCorn/CornStack/blob/main/README.md).

## Pick a Skill

The default entry is [`/corn-mode`](../corn-mode/SKILL.md) (4-layer router: `Mode -> Playbooks -> Skills -> Principles`; runs local Two-Way Doors directly and pauses with a diff + rollback path at One-Way Doors). Read a skill before recommending it and give one concrete prompt:

| The user wants to | Skill |
|---|---|
| Run multi-step engineering with full orchestration and gates | [`/corn-mode`](../corn-mode/SKILL.md) |
| Audit tests, run live black-box E2E QA, or dogfood user flows | [`/verify`](../verify/SKILL.md) |
| Review a diff, PR, or design from first principles with decisive verdict | [`/linus-review`](../linus-review/SKILL.md) |
| Diagnose architecture health, hotspots, cycles, or CI boundaries (S1–S8) | [`/arch-audit`](../arch-audit/SKILL.md) |
| Enforce AST/linter structural rules with paired tests and Ratchet baselines | [`/structural-guard`](../structural-guard/SKILL.md) |
| Generate source-grounded Mermaid diagrams or CLI-rendered `.svg`/`.png` views | [`/create-diagram`](../create-diagram/SKILL.md) |
| Write, tighten, unslop, or `--drift-audit` docs, READMEs, RFCs, or PRs | [`/doc-write`](../doc-write/SKILL.md) |
| Map practitioner vocabulary, framing architecture, and elevate asks or draft prompts | [`/lexicon`](../lexicon/SKILL.md) |
| Explore a codebase or topic point-to-line-to-plane in a living concept doc | [`/drill-with-docs`](../drill-with-docs/SKILL.md) |
| Run baseline-measured `speed`, `memory`, `prune`, `props`, `prove`, or `all` passes | [`/forge`](../forge/SKILL.md) |
| Distill session friction into checks/rules via blinded A/B ablation | [`/reflect`](../reflect/SKILL.md) |
| Configure per-role model tiers and reasoning effort for the 7 `corn-*` agents | [`/setup-corn-stack`](../setup-corn-stack/SKILL.md) |
| Navigate `corn-stack`, pick skills, or fix a stalled run | `/corn-help` |

**Close calls:** `/linus-review` critiques design/diff/PRs (`Review Verdict`), `/verify` proves runtime behavior & test integrity (`Gate Verdict`), `/arch-audit` diagnoses static structure & hotspots, and `/structural-guard` encodes blocking rules. `/lexicon` maps terms and elevates prompts (read-only); `/drill-with-docs` runs multi-turn living-doc exploration. `/forge` runs measured optimization passes; `build` delivers a feature spec. `/reflect` triages general friction across tiers; `/structural-guard` builds the repo's rule suite.

## Playbooks and Principles

The 4 Playbooks live inside `skills/corn-mode/playbooks/` and are invoked via `/corn-mode` in natural language:
- [`build`](../corn-mode/playbooks/build.md): "build `<feature>` end-to-end" (pointer-only exploration, Canary Batch preflight, conditional Explain-Back Gate).
- [`bugfix`](../corn-mode/playbooks/bugfix.md): "fix `<bug>`", `/corn-mode --guard-only`, or `/corn-mode --from-history [range]` (Sibling Audit, Defect Guard, Revert Proof).
- [`triage`](../corn-mode/playbooks/triage.md): "triage and deliver these items" with optional `--plan-only` or `--stop-on-fail`.
- [`handoff`](../corn-mode/playbooks/handoff.md): "pause safely", "resume this branch", phase-boundary hygiene, or "clean up merged worktrees".

Leaf `principle-*` skills govern engineering judgment (`Verify with Evidence`, `Fresh Independent Review`, `Design Around Data`, `Earn Every Abstraction`, `Preserve External Contracts`, etc.)—steer by principle name or invoke `/principle-<name>` on demand.

## Reply

Lead with the answer. Give at most one copy-pasteable example prompt in a code block (adapted from [`references/recipes.md`](references/recipes.md) when one fits), then the public GitHub link (`https://github.com/YuMingCorn/CornStack/blob/main/<path>`). Keep it short unless the user asked for the full map.
