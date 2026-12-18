**English** | [繁體中文](README.zh-TW.md)

# corn-stack

`corn-stack` is a focused skills playbook and subagent configuration for Antigravity CLI (`agy`), Claude Code, and Codex. It packages 7 subagents and 8 non-overlapping skills around one router skill, [`/corn-mode`](./skills/corn-mode/SKILL.md) (invoked as `/corn-stack:corn-mode` when installed as a plugin).

Edit source files in `agents/` and `skills/`. Run [`build.ps1`](./build.ps1) to generate the Claude Code and Codex copies in `targets/`.

## Playbooks and routing

Start with [`/corn-stack:corn-mode`](./skills/corn-mode/SKILL.md) (or `/corn-mode` on a standalone install) to match a task to a playbook or skill. When `/corn-stack:corn-mode` delegates work to a subagent, it injects [`worker.md`](./skills/corn-mode/worker.md) so the subagent follows the same verification rules.

| Task | Route | Output |
|---|---|---|
| Analyze underlying principles or test design assumptions | [`/first-principle`](./skills/first-principle/SKILL.md) | Axioms, rebuilt solution, and trade-offs |
| Audit a test suite for AI mock-slop and tautologies | [`/test-slop-audit`](./skills/test-slop-audit/SKILL.md) | Scanner output, Two-Edit Bar classification, and rewrite targets |
| Run full verification and black-box adversarial QA | [`playbooks/verify.md`](./skills/corn-mode/playbooks/verify.md), [`/test-slop-audit`](./skills/test-slop-audit/SKILL.md), and [`/adversarial-qa`](./skills/adversarial-qa/SKILL.md) | Evidence log and binary verdict (`APPROVED` or `REJECTED`) |
| Audit software architecture, hotspots, boundaries, and CI guardrails | [`playbooks/arch-audit.md`](./skills/corn-mode/playbooks/arch-audit.md) and [`/arch-audit`](./skills/arch-audit/SKILL.md) | Read-only S1–S5 diagnosis, hotspot ranking, S6 migration plan, and optional S7–S8 refactoring |
| Visualize a codebase as Clean SaaS architecture, flowchart, or sequence diagrams (or inline Mermaid) | [`/arch-diagram`](./skills/arch-diagram/SKILL.md) | Preflight menu, statically grounded SVG/4K PNG diagrams (light/dark), and independent visual check |
| Translate domain vocabulary for a human reader | [`playbooks/lexicon.md`](./skills/corn-mode/playbooks/lexicon.md) and [`/lexicon`](./skills/lexicon/SKILL.md) | Nouns, verbs, adjectives, comparisons, and sample sentences |
| Implement a scoped feature | [`playbooks/build.md`](./skills/corn-mode/playbooks/build.md) | Plan, code, tests, and independent check |
| Reproduce and fix a bug | [`playbooks/bugfix.md`](./skills/corn-mode/playbooks/bugfix.md) | Failing reproducer, root-cause fix, and passing check |
| Optimize speed, cut memory, prune code, add property tests, or prove invariants | [`/forge`](./skills/forge/SKILL.md) | Baseline and final measurements with verified diff |

### Usage examples

```text
/corn-stack:corn-mode verify src/auth
/corn-stack:corn-mode slop-audit tests/
/corn-stack:corn-mode arch-audit src/
/corn-stack:corn-mode diagram src/runtime --type seq
/corn-stack:corn-mode lexicon distributed consensus
/corn-stack:corn-mode analyze the principles behind our cache invalidation race
/corn-stack:corn-mode bugfix CLI hangs on Windows when stdin is empty
/corn-stack:corn-mode build dry-run diff output for the exporter
/corn-stack:corn-mode forge prune src/parser
```

## Rules

`/corn-stack:corn-mode` and [`worker.md`](./skills/corn-mode/worker.md) enforce six rules:

1. Verify every claim with command output, an exit code, or a diff. Treat code inspection alone as `UNVERIFIED`.
2. Separate implementation from verification. The agent that edits code or drafts a diagram spec does not approve it; dispatch a fresh `checker` or Breaker subagent.
3. Require tests to fail when observable behavior breaks and pass when internals change without changing behavior.
4. Trace a defect to the first invalid state and change only what is needed to fix it.
5. Run wide searches, multi-file audits, web lookups, and black-box checks in subagents to keep the main context small.
6. Run reversible local commands directly. Ask for confirmation before pushing, opening a pull request, deleting user data, or overwriting newer files at home.

## Skills

All 8 skills require manual invocation. Antigravity reads `"Use only when ..."` in the description, Claude Code reads `disable-model-invocation: true`, and Codex reads `agents/openai.yaml`.

Invoke a skill with `/corn-stack:<name>` in an Antigravity or Claude Code plugin install, `/name` in a standalone install, or `$name` in Codex. Seven skills run standalone. `/corn-mode` reads sibling files under `../<name>/SKILL.md` and requires the full bundle.

<details>
<summary>All 8 skills</summary>

| Skill | Supported tools | Function |
|---|---|---|
| [`/corn-mode`](./skills/corn-mode/SKILL.md) | Antigravity CLI, Claude Code, Codex | Entrypoint router (`/corn-stack:corn-mode` in plugin installs) orchestrating playbooks, `/test-slop-audit`, `/adversarial-qa`, `/arch-audit`, `/arch-diagram`, `/lexicon`, `/first-principle`, and `/forge`. |
| [`/test-slop-audit`](./skills/test-slop-audit/SKILL.md) | Antigravity CLI, Claude Code, Codex | Runs [`audit_test_slop.py`](./skills/test-slop-audit/scripts/audit_test_slop.py) against a test directory and classifies mocked-SUT, spy, tautology, and error-swallowing violations using [`slop-test-audit.md`](./skills/test-slop-audit/references/slop-test-audit.md) (Two-Edit Bar). |
| [`/adversarial-qa`](./skills/adversarial-qa/SKILL.md) | Antigravity CLI, Claude Code, Codex | Language-agnostic Zero-Trust three-layer QA framework ([`zero-trust-constitution.md`](./skills/adversarial-qa/guardrails/zero-trust-constitution.md) + 5 stateless atomic skills + [`zero-trust-e2e-gate.md`](./skills/adversarial-qa/playbooks/zero-trust-e2e-gate.md)) covering [`attack-matrix.md`](./skills/adversarial-qa/references/attack-matrix.md), 0-bug Hell-Mode Round 2, and optional Regression Defense Loop, outputting binary `APPROVED` or `REJECTED`. |
| [`/arch-audit`](./skills/arch-audit/SKILL.md) | Antigravity CLI, Claude Code, Codex | Language-agnostic architecture health audit (S1–S8) with natural-language routing, zero-dependency [`git_hotspots.py`](./skills/arch-audit/scripts/git_hotspots.py) baseline scanner (with native `git log` fallback), read-only stop after Phase 3 by default, and CI fitness function guardrails. |
| [`/arch-diagram`](./skills/arch-diagram/SKILL.md) | Antigravity CLI, Claude Code, Codex | Runs preflight environment check (auto-degrading SVG+4K PNG -> SVG-only -> pure-text Mermaid when browser or Python is absent) and interactive picker, grounds diagrams via read-only codebase inspection, renders light/dark Clean SaaS diagrams via [`render_diagram.py`](./skills/arch-diagram/scripts/render_diagram.py) with `--strict` linting, and verifies via fresh `checker` against [`review-checklist.md`](./skills/arch-diagram/references/review-checklist.md). |
| [`/lexicon`](./skills/lexicon/SKILL.md) | Antigravity CLI, Claude Code, Codex | Extracts verified nouns, verbs, and adjectives for a domain, with translations, usage boundaries, confusable pairs, and search terms. Read-only. |
| [`/first-principle`](./skills/first-principle/SKILL.md) | Antigravity CLI, Claude Code, Codex | Separates assumptions into axioms, conventions, and unverified beliefs, then derives a solution from axioms alone. |
| [`/forge`](./skills/forge/SKILL.md) | Antigravity CLI, Claude Code, Codex | Runs measured `speed`, `memory`, `prune`, `props`, `prove`, or `all` engineering passes against a captured baseline. |

</details>

## Subagents and models

Subagent configs do not pin versioned model slugs. Every subagent inherits the active session model by default. When a task needs a faster or deeper tier, `/corn-stack:corn-mode` selects a versionless alias (`flash` or `pro` in Antigravity, `haiku`, `sonnet`, or `opus` in Claude Code, and the session default in Codex).

<details>
<summary>All 7 subagents</summary>

| Agent | Antigravity tools | Claude Code tools | Role |
|---|---|---|---|
| [`explore`](./agents/explore.md) | `read_file`, `run_command` | `Read, Grep, Glob` | Read-only local lookup for known targets; returns `path:line`. |
| [`search`](./agents/search.md) | `read_file`, `run_command` | `Read, Grep, Glob` | Read-only local search for cross-file tracing and root-cause lookup. |
| [`web-research`](./agents/web-research.md) | `search_web` | `WebSearch, WebFetch` | Web lookup against primary docs and specs; cites URL and date. |
| [`audit`](./agents/audit.md) | `read_file`, `run_command` | `Read, Grep, Glob` | Multi-file checklist audit; reports violations only. |
| [`worker`](./agents/worker.md) | Full tool list | Full tool list | Repetitive batch edits with mechanical checks; does not write code logic. |
| [`builder`](./agents/builder.md) | Full tool list | Full tool list | Implements scoped code and file edits from a brief. |
| [`checker`](./agents/checker.md) | `read_file`, `run_command`, `manage_task` | `Read, Grep, Glob, Bash` (`disallowedTools: Write, Edit, NotebookEdit`) | Read-only verification against a brief; returns `PASS` or `FAIL`. |

Tool differences:

- Antigravity CLI loads `agents/*.md` directly and restricts read-only roles by instruction.
- Claude Code loads `targets/claude/agents/*.md` with native `tools` and `disallowedTools` fields and no `model` field.
- Codex loads `targets/codex/agents/*.toml` with no `model` field and restricts tools by instruction.

</details>

## Install

Use one installation method per machine. Installing both the Antigravity plugin and standalone copies loads duplicate skills.

### Antigravity plugin

Install the [`plugin.json`](./plugin.json) bundle to register skills under `/corn-stack:<name>`:

```powershell
agy plugin install https://github.com/YuMingCorn/CornStack
```

### Claude Code plugin

Register [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) to install the generated `targets/claude` bundle under `/corn-stack:<name>`:

```text
/plugin marketplace add YuMingCorn/CornStack
/plugin install corn-stack@corn-stack-marketplace
```

### Standalone deployment

On Windows, clone the repository and run [`deploy.ps1`](./deploy.ps1):

```powershell
git clone https://github.com/YuMingCorn/CornStack.git
cd CornStack

# Antigravity CLI only (default)
powershell -ExecutionPolicy Bypass -File .\deploy.ps1

# Claude Code only
powershell -ExecutionPolicy Bypass -File .\deploy.ps1 -Claude

# Antigravity CLI, Claude Code, and Codex
powershell -ExecutionPolicy Bypass -File .\deploy.ps1 -All
```

On macOS or Linux, copy files manually:

| Tool | Source | Destination |
|---|---|---|
| Antigravity CLI | `agents/*`, `skills/*` | `~/.gemini/config/agents/`, `~/.agents/skills/` |
| Claude Code | `targets/claude/agents/*`, `targets/claude/skills/*` | `~/.claude/agents/`, `~/.claude/skills/` |
| Codex | `targets/codex/agents/*`, `targets/codex/skills/*` | `~/.codex/agents/`, `~/.agents/skills/` |

Restart the CLI after installation.

## Repository layout

| Path | Contents |
|---|---|
| [`plugin.json`](./plugin.json) | Antigravity plugin manifest for `corn-stack`. |
| [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) | Claude Code marketplace catalog pointing to `./targets/claude`. |
| `agents/` | 7 subagents in Antigravity CLI format. Source of truth. |
| `skills/` | 8 skills in Agent Skills format. Source of truth. |
| `targets/` | Generated Claude Code (`targets/claude/`) and Codex (`targets/codex/`) copies. Do not edit manually. |
| [`build.ps1`](./build.ps1) | Regenerates `targets/` from `agents/`, `skills/`, and `plugin.json`. |
| [`deploy.ps1`](./deploy.ps1) | Deploys settings to the home directory (`-DryRun`, `-All`, `-Claude`, `-Codex`, `-Prune`, `-Force`). |
| [`check.ps1`](./check.ps1) | Validates agents, skills, README sync, `targets/`, ASCII-only `.ps1`, `plugin.json`, and internal links. |
| [`backup.ps1`](./backup.ps1) | Copies tracked Antigravity files edited in the home directory back into the repository. |

<details>
<summary>Editing workflow</summary>

1. Edit files under `agents/` or `skills/`.
2. Run `powershell -ExecutionPolicy Bypass -File .\build.ps1`.
3. Update `README.md` and `README.zh-TW.md` together.
4. Run `powershell -ExecutionPolicy Bypass -File .\check.ps1` and confirm it outputs `PASS`.
5. Preview before deploying:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\deploy.ps1 -All -DryRun
   powershell -ExecutionPolicy Bypass -File .\deploy.ps1 -All
   ```
   `deploy.ps1` backs up existing files to `%TEMP%\agent-deploy-backup\` and stops when a file at home is newer than the repository copy.
6. Commit `targets/` with its source files. Scripts require Windows PowerShell 5.1, `robocopy`, ASCII-only `.ps1`, and LF line endings (`.gitattributes`).

</details>

## License

[MIT](./LICENSE)
