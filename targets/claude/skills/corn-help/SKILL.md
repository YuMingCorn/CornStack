---
name: corn-help
description: "Guides users through corn-stack setup, /corn-mode, and picking the right skill, playbook, or principle for a task. Use only when the user types /corn-help."
argument-hint: "[optional question about setup, /corn-mode, skills, or troubleshooting]"
disable-model-invocation: true
---

# Corn Help

Answer the user's question about `corn-stack`, hand them a prompt they can send, and link the file the answer came from. **For a help question, do not start the work**: a `corn-stack` run spends real tokens and edits files, so let the user send the prompt.

A message asking for actual work (for example, "use corn-stack to fix this bug") is not a help question: read [`../corn-mode/SKILL.md`](../corn-mode/SKILL.md) and do the work under it. Read any routed file before quoting it, and give the user the public GitHub link `https://github.com/YuMingCorn/CornStack/blob/main/` followed by its repo path. Reply in the user's language (default Traditional Chinese when asked in Chinese, English when asked in English).

## Find out what they need

Infer the need from the message and conversation. If unclear, ask one multiple-choice question (using `ask_question` or the harness structured picker when available) with these 5 choices, then answer only what they pick:

- Get set up
- Start a task with `/corn-mode`
- Pick a skill for a situation
- Fix a run that went wrong
- Make `corn-stack` my own

Check live workspace/user state and mention it only when relevant:

- **Missing model config** (`~/.claude/rules/corn-stack-models.md` in Claude Code; `~/.agents/corn-stack-models.md` in Antigravity CLI / Codex): all 7 `corn-*` roles inherit the session model until [`/setup-corn-stack`](../setup-corn-stack/SKILL.md) runs. When relevant (new user, setup/cost question, or model-dependent question), offer **Now** (`/setup-corn-stack`) vs. **Later** at most once per chat.
- **No project-local `verify-*/` skill** under `.agents/skills/`, `.claude/skills/`, `.cursor/skills/`, or `.pi/skills/`: mention `/verify --dogfood --init` when asking about proving real user flows.
- **No structural guard config** (`sgconfig.yml` or repo linter rule suite): mention [`/structural-guard`](../structural-guard/SKILL.md) when asking how to stop recurring boundary or agent mistakes.
- **Duplicate or stale install:** if both a plugin bundle (`~/.gemini/config/plugins/corn-stack/` or Claude marketplace install) and standalone manual copies (`~/.agents/skills/` or `~/.claude/skills/` containing `corn-mode` or retired skills) exist—or when working inside a local `corn-stack` source checkout whose installed plugin version differs—warn once and point to the single-method install/update steps under **Get set up**.

## Get set up

1. **Install one method per machine** (mixing bundles and manual copies loads duplicate skills), then restart your CLI:
   - **Antigravity CLI:** `agy plugin install https://github.com/YuMingCorn/CornStack` (plugin commands use `/corn-stack:<name>`).
   - **Claude Code:** `/plugin marketplace add YuMingCorn/CornStack`, then `/plugin install corn-stack@corn-stack-marketplace` (plugin commands use `/corn-stack:<name>`).
   - **Codex:** clone `https://github.com/YuMingCorn/CornStack.git` and copy `targets/codex/agents/*` to `~/.codex/agents/` and `targets/codex/skills/*` to `~/.agents/skills/` (invoke as `$<name>`).
   - Standalone manual copies use `/<name>`. Full install and update commands live in [`../../README.md`](../../README.md) and [`../../README.zh-TW.md`](../../README.zh-TW.md).
2. **Optional model setup:** run [`/setup-corn-stack`](../setup-corn-stack/SKILL.md) to pick a per-role preset (`small`, `medium`, `large`, or `custom`), or keep the built-in versionless `inherit` default across all 7 `corn-*` agents.
3. **Start a real task:** send `/corn-mode` with a clear goal and an observable pass/fail check. Offer to help word their first prompt per [`references/prompting.md`](references/prompting.md).

**Cost control:** If token cost is a concern, say where tokens go and how to trim spend. `corn-stack` spends extra tokens on specialized subagents (`corn-explore`, `corn-search`, `corn-web-research`, `corn-audit`, `corn-worker`, `corn-builder`, `corn-checker`). Rerun `/setup-corn-stack` with `small` or cheaper tiers for lightweight roles (`corn-explore`, `corn-audit`, `corn-worker`), or invoke a standalone skill directly when full `/corn-mode` orchestration is not needed.

## Start a task with `/corn-mode`

[`/corn-mode`](../corn-mode/SKILL.md) is the single-entry router across the 4-layer architecture (`Mode -> Playbooks -> Skills -> Principles`). Describe the task in plain language: it routes intent to a Playbook or Skill, copies multi-step playbook steps into the checklist tool (`update_steps` in Antigravity), and prepends `worker.md` to every dispatched subagent.

A strong `/corn-mode` prompt states the goal and an observable done check without hand-writing a sequence of skill names. During execution, `corn-mode` runs reversible local **Two-Way Doors** directly and pauses with a deterministic diff and compensation path at **One-Way Doors** (`git push`, any PR including draft PRs, protected merges, destructive deletes, external config overwrites). Read [`references/prompting.md`](references/prompting.md) before helping word a prompt.

## Pick a skill

The default is [`/corn-mode`](../corn-mode/SKILL.md). Read a skill before recommending it, and give one concrete prompt.

| The user wants to | Skill |
|---|---|
| Run multi-step engineering with full orchestration and gates | [`/corn-mode`](../corn-mode/SKILL.md) |
| Audit tests, run live black-box E2E QA, or dogfood user flows | [`/verify`](../verify/SKILL.md) |
| Review a diff, PR, or design from first principles with decisive verdict | [`/linus-review`](../linus-review/SKILL.md) |
| Diagnose architecture health, hotspots, cycles, or CI boundaries (S1–S8) | [`/arch-audit`](../arch-audit/SKILL.md) |
| Enforce AST/linter structural rules with paired tests and Ratchet baselines | [`/structural-guard`](../structural-guard/SKILL.md) |
| Generate source-grounded Mermaid diagrams or rendered `.svg`/`.png` views | [`/create-diagram`](../create-diagram/SKILL.md) |
| Write, tighten, unslop, or `--drift-audit` docs, READMEs, RFCs, or PRs | [`/doc-write`](../doc-write/SKILL.md) |
| Map practitioner vocabulary, framing architecture, and elevate fuzzy asks or draft prompts (engineering, learning, research) | [`/lexicon`](../lexicon/SKILL.md) |
| Explore a codebase or topic point-to-line-to-plane in a living concept doc | [`/drill-with-docs`](../drill-with-docs/SKILL.md) |
| Run baseline-measured `speed`, `memory`, `prune`, `props`, `prove`, or `all` passes | [`/forge`](../forge/SKILL.md) |
| Distill session friction into structural checks/rules via A/B eval ablation | [`/reflect`](../reflect/SKILL.md) |
| Configure per-role model tiers and reasoning effort for the 7 `corn-*` agents | [`/setup-corn-stack`](../setup-corn-stack/SKILL.md) |
| Navigate `corn-stack`, pick skills, or fix a stalled run | `/corn-help` |

If a sibling skill directory is missing from this table, read its frontmatter and route by its description.

**Close calls:**

- `/verify --test-audit` statically catches mock-slop via the Two-Edit Bar; `--adversarial` attacks the built artifact black-box; `--dogfood` drives real user journeys (`--init` scaffolds `<project-skills>/verify-<app>/`).
- `/linus-review` runs read-only design, diff, and PR critique (`Review Verdict`); `/verify` proves runtime behavior and test integrity (`Gate Verdict`); `/arch-audit` diagnoses repo-wide static structure and git hotspots; `build`'s Explain-Back Gate checks reviewer comprehension before merge.
- `/arch-audit` diagnoses hotspots, coupling, and refactoring plans; `/structural-guard` encodes deterministic boundary rules and Ratchet baselines into blocking checks.
- `/lexicon` maps specialist terms, novice-to-practitioner phrasing, and framing/cognitive lenses to craft a high-leverage engineering, learning, or research prompt (read-only); `/drill-with-docs` runs multi-turn point-to-line-to-plane exploration synced to a Living Concept Doc.
- `bugfix` playbook isolates one root cause with Sibling Audit, Defect Guard, and Revert Proof; `triage` playbook splits and executes multi-item batches sequentially.
- `/forge` optimizes measured speed, memory, LOC, properties, or invariants; `build` playbook delivers a feature spec end-to-end.
- `/reflect` triages general session friction across tiers (`check` -> `principle` -> `playbook/skill`); `/structural-guard` builds and evolves the repo's automated rule suite.

## Playbooks and principles

The 4 Playbooks live inside `skills/corn-mode/playbooks/` and have no standalone slash commands; invoke them through `/corn-mode` with natural phrases:

- [`build`](../corn-mode/playbooks/build.md): "build `<feature>` end-to-end" or "implement `<spec>`" (adds Canary Batch preflight and conditional Explain-Back Gate).
- [`bugfix`](../corn-mode/playbooks/bugfix.md): "fix `<bug>`", `/corn-mode --guard-only` (harden an existing fix with a Defect Guard + Revert Proof), or `/corn-mode --from-history [range]` (mine recent commits for unguarded fixes).
- [`triage`](../corn-mode/playbooks/triage.md): "triage and deliver these items" with optional `--plan-only` (lock ordered plan only) or `--stop-on-fail` (halt on first blocker).
- [`handoff`](../corn-mode/playbooks/handoff.md): "pause safely", "resume this branch", or "clean up merged worktrees" against live VCS/PR/CI state.

The compact leaf `principle-*` skills govern engineering judgment across `corn-mode` and standalone skills (for example, `Verify with Evidence`, `Fresh Independent Review`, `Design Around Data`, `Earn Every Abstraction`, and `Preserve External Contracts`). Steer with a principle name ("apply Design Around Data") or type `/principle-<name>` on demand.

## Fix a run that went wrong

| Symptom | Fix |
|---|---|
| Skill didn't auto-load from prose | All skills set `disable-model-invocation: true`; type `/<name>` (or `/corn-stack:<name>` / `$<name>`). |
| Model override ignored or slug rejected | Overrides apply to new chats; check `~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md`, or rerun `/setup-corn-stack` (rejected slugs fall back to `inherit`). |
| High token cost | See **Cost control** under **Get set up**. |
| Agent claims done from a green build without real proof | Steer with `Verify with Evidence`: ask for verbatim command output, exit code, or diff. |
| Agent repeats the same broken fix twice | Steer with `Reason from First Principles` to strip assumptions before patching again. |
| Parallel subagents collided on files | Give parallel workers read-only scopes or distinct files/worktrees; run batch edits via `triage` sequentially. |
| Unattended run stopped mid-way | It hit a **One-Way Door** (`git push`, PR, protected merge, delete, external config); review the diff and explicitly approve. |
| Complex diff feels opaque before merge | Ask for the `build` playbook's read-only **Explain-Back Gate** walkthrough before approving. |

For one-line steers and prompt patterns, read [`references/prompting.md`](references/prompting.md).

## Make `corn-stack` my own

- [`/reflect`](../reflect/SKILL.md): distill recurring session friction (`>= 2` hits or a high-cost failure) using A/B context-file ablation against `evals/`, deleting zero-lift sediment and escalating repeat prose failures to mechanical checks.
- [`/structural-guard`](../structural-guard/SKILL.md): encode recurring repo traps into blocking AST or linter rules with `valid`/`invalid` tests and one-way Ratchet baselines.
- **Editing inside the `corn-stack` repo:** edit sources under `agents/` or `skills/`, run `powershell -ExecutionPolicy Bypass -File .\build.ps1`, update `README.md` and `README.zh-TW.md` together, and confirm `powershell -ExecutionPolicy Bypass -File .\check.ps1` exits `0`.

## Reply

Lead with the answer. Give at most one copy-pasteable example prompt in a code block (adapted from [`references/recipes.md`](references/recipes.md) when one fits), then the public GitHub link (`https://github.com/YuMingCorn/CornStack/blob/main/<path>`). Keep it short unless the user asked for the whole map.
