**English** | [繁體中文](README.zh-TW.md)

# corn-stack `v0.2.0`

`corn-stack` is a focused skills playbook and subagent configuration for Antigravity CLI (`agy`), Claude Code, and Codex. It packages 7 subagents and 15 skills in a 4-layer architecture (**Mode** -> **Playbooks** -> **Skills** -> **Principles**; see [GLOSSARY.md](GLOSSARY.md) and `docs/adr/`), centered on [`/corn-mode`](./skills/corn-mode/SKILL.md) (invoked as `/corn-stack:corn-mode` when installed as a plugin).

Edit source files in `agents/` and `skills/`. Run [`build.ps1`](./build.ps1) to generate the Claude Code and Codex copies in `targets/`.

## Playbooks and routing

Start with [`/corn-stack:corn-mode`](./skills/corn-mode/SKILL.md) (or `/corn-mode` on a standalone install) and describe what you want in plain language — **no subcommands or flags to memorize**. All arguments are optional; calling a skill with no arguments triggers auto-detection or a short interactive prompt. When `/corn-stack:corn-mode` delegates work to a subagent, it injects [`worker.md`](./skills/corn-mode/worker.md) so the subagent follows the same verification rules.

| Task | Route | Output |
|---|---|---|
| Configure per-role subagent model choices and reasoning budget (`small`, `medium`, or `large`) | [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) | User-level model config (`corn-stack-models.md`) |
| Analyze underlying principles or test design assumptions | [`/first-principle`](./skills/first-principle/SKILL.md) | Axioms, rebuilt solution, and trade-offs |
| Audit a test suite for AI mock-slop and tautologies | [`/test-slop-audit`](./skills/test-slop-audit/SKILL.md) | Scanner output, Two-Edit Bar classification, and rewrite targets |
| Run full verification and black-box adversarial QA | [`playbooks/verify.md`](./skills/corn-mode/playbooks/verify.md), [`/test-slop-audit`](./skills/test-slop-audit/SKILL.md), and [`/adversarial-qa`](./skills/adversarial-qa/SKILL.md) | Evidence log and binary verdict (`APPROVED` or `REJECTED`) |
| Audit software architecture, hotspots, boundaries, and CI guardrails | [`playbooks/arch-audit.md`](./skills/corn-mode/playbooks/arch-audit.md) and [`/arch-audit`](./skills/arch-audit/SKILL.md) | Read-only S1–S5 diagnosis, hotspot ranking, S6 migration plan, and optional S7–S8 refactoring |
| Visualize a codebase as Clean SaaS architecture, flowchart, or sequence diagrams (or inline Mermaid) | [`/arch-diagram`](./skills/arch-diagram/SKILL.md) | Statically grounded SVG/4K PNG diagrams, offline self-contained HTML Diagram Viewer (pan/zoom, search, `path:line` inspector drawer, live Light/Dark toggle), Markdown Diagram Guide for suites, and independent visual check |
| Turn a fuzzy request into domain terms & a sharp prompt | [`/lexicon`](./skills/lexicon/SKILL.md) | Ready-to-copy elevated prompt + compact term mapping |
| Implement a scoped feature | [`playbooks/build.md`](./skills/corn-mode/playbooks/build.md) | Plan, code, tests, and independent check |
| Reproduce and fix a bug | [`playbooks/bugfix.md`](./skills/corn-mode/playbooks/bugfix.md) | Failing reproducer, root-cause fix, and passing check |
| Optimize speed, cut memory, prune code, add property tests, or prove invariants | [`/forge`](./skills/forge/SKILL.md) | Baseline and final measurements with verified diff |

### Usage examples

Just talk in plain language (or run with zero arguments for interactive setup/detection):

```text
/corn-stack:setup-corn-stack
/corn-stack:corn-mode verify my changes in src/auth before release
/corn-stack:corn-mode check whether tests/ has fake green or mock-slop tests
/corn-stack:corn-mode audit the architecture and hotspots in src/
/corn-stack:corn-mode draw a sequence diagram of src/runtime
/corn-stack:corn-mode explain the key vocabulary of distributed consensus
/corn-stack:corn-mode break down the cache invalidation race from first principles
/corn-stack:corn-mode fix the bug where the CLI hangs on Windows when stdin is empty
/corn-stack:corn-mode add dry-run diff preview to the exporter
/corn-stack:corn-mode prune dead code in src/parser without breaking behavior
```

## Rules

`/corn-stack:corn-mode` and [`worker.md`](./skills/corn-mode/worker.md) enforce six rules (codified as the 6 reusable `principle-*` skills):

1. Verify every claim with command output, an exit code, or a diff. Treat code inspection alone as `UNVERIFIED`.
2. Separate implementation from verification. The agent that edits code or drafts a diagram spec does not approve it; dispatch a fresh `checker` or Breaker subagent.
3. Require tests to fail when observable behavior breaks and pass when internals change without changing behavior.
4. Trace a defect to the first invalid state and change only what is needed to fix it.
5. Run wide searches, multi-file audits, web lookups, and black-box checks in subagents to keep the main context small.
6. Run reversible local commands directly. Ask for confirmation before pushing, opening a pull request, deleting user data, or modifying files outside scope.

## Skills

All 15 skills require manual invocation. Every source `SKILL.md` sets `disable-model-invocation: true` and `"Use only when ..."` in its description; Codex targets also include `agents/openai.yaml`.

Invoke a skill with `/corn-stack:<name>` in an Antigravity or Claude Code plugin install, `/name` in a standalone install, or `$name` in Codex. The 4-layer architecture separates dependencies strictly downward: **Mode** (`/corn-mode`) -> **Playbooks** (`skills/corn-mode/playbooks/*.md`) -> **Skills** (8 standalone capabilities) -> **Principles** (6 leaf rule skills). Standard Skills and Principles never depend upward on `/corn-mode` or laterally on sibling Skills.

<details>
<summary>All 15 skills (grouped by layer)</summary>

### Mode (1)

| Skill | Supported tools | Function |
|---|---|---|
| [`/corn-mode`](./skills/corn-mode/SKILL.md) | Antigravity CLI, Claude Code, Codex | Entrypoint router (`/corn-stack:corn-mode` in plugin installs) owning `playbooks/` and orchestrating Skills, Principles, and subagents. |

### Skills (8)

| Skill | Supported tools | Function |
|---|---|---|
| [`/adversarial-qa`](./skills/adversarial-qa/SKILL.md) | Antigravity CLI, Claude Code, Codex | Language-agnostic Zero-Trust QA gate covering adversarial attack probes, 0-bug Hell-Mode Round 2, and optional Regression Defense Loop, outputting binary `APPROVED` or `REJECTED`. |
| [`/arch-audit`](./skills/arch-audit/SKILL.md) | Antigravity CLI, Claude Code, Codex | Language-agnostic architecture health audit (S1–S8) with natural-language routing, zero-dependency [`git_hotspots.py`](./skills/arch-audit/scripts/git_hotspots.py) baseline scanner (with native `git log` fallback), read-only stop after Phase 3 by default, and CI fitness function guardrails. |
| [`/arch-diagram`](./skills/arch-diagram/SKILL.md) | Antigravity CLI, Claude Code, Codex | Runs preflight environment check (auto-degrading SVG+4K PNG+HTML -> SVG+HTML -> pure-text Mermaid when browser or Python is absent) and zero-arg auto-selection, grounds diagrams via read-only inspection with `path:line` evidence, renders light/dark Clean SaaS SVGs, 4K PNGs, offline self-contained HTML Diagram Viewers (pan/zoom, search, inspector drawer with `path:line` evidence, live Light/Dark toggle), and Markdown Diagram Guides for suites via [`render_diagram.py`](./skills/arch-diagram/scripts/render_diagram.py) with `--strict` linting, and verifies via fresh `checker` against [`review-checklist.md`](./skills/arch-diagram/references/review-checklist.md). |
| [`/first-principle`](./skills/first-principle/SKILL.md) | Antigravity CLI, Claude Code, Codex | Separates assumptions into axioms, conventions, and unverified beliefs, then derives a solution from axioms alone. |
| [`/forge`](./skills/forge/SKILL.md) | Antigravity CLI, Claude Code, Codex | Runs measured `speed`, `memory`, `prune`, `props`, `prove`, or `all` engineering passes against a captured baseline. |
| [`/lexicon`](./skills/lexicon/SKILL.md) | Antigravity CLI, Claude Code, Codex | Turns a fuzzy natural-language request into verified exact-hit domain terms and a ready-to-copy high-precision prompt (**Prompt Elevation**) with low cognitive load, plus light 1-round scoping when too vague. Read-only. |
| [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) | Antigravity CLI, Claude Code, Codex | Detects available models/tiers, maps `small`, `medium`, or `large` reasoning budgets across the 7 subagent roles, and writes `~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md`. |
| [`/test-slop-audit`](./skills/test-slop-audit/SKILL.md) | Antigravity CLI, Claude Code, Codex | Runs [`audit_test_slop.py`](./skills/test-slop-audit/scripts/audit_test_slop.py) against a test directory and classifies mocked-SUT, spy, tautology, and error-swallowing violations using [`slop-test-audit.md`](./skills/test-slop-audit/references/slop-test-audit.md) (Two-Edit Bar). |

### Principles (6)

| Skill | Supported tools | Function |
|---|---|---|
| [`/principle-verify-with-evidence`](./skills/principle-verify-with-evidence/SKILL.md) | Antigravity CLI, Claude Code, Codex | Requires command output, exit code, or diff for every claim; treats inspection alone as `UNVERIFIED`. |
| [`/principle-fresh-independent-review`](./skills/principle-fresh-independent-review/SKILL.md) | Antigravity CLI, Claude Code, Codex | Enforces separation of implementation and verification via a fresh read-only `checker` or Breaker. |
| [`/principle-measure-before-changing`](./skills/principle-measure-before-changing/SKILL.md) | Antigravity CLI, Claude Code, Codex | Requires a reproducible baseline measurement before optimizing speed, memory, or code size. |
| [`/principle-diagnose-before-refactoring`](./skills/principle-diagnose-before-refactoring/SKILL.md) | Antigravity CLI, Claude Code, Codex | Requires root-cause tracing or read-only structural diagnosis before patching or refactoring. |
| [`/principle-test-behavior-not-mocks`](./skills/principle-test-behavior-not-mocks/SKILL.md) | Antigravity CLI, Claude Code, Codex | Enforces Two-Edit Bar tests that fail on broken behavior and survive internal refactors without mocking the SUT. |
| [`/principle-ground-in-source-truth`](./skills/principle-ground-in-source-truth/SKILL.md) | Antigravity CLI, Claude Code, Codex | Grounds claims, diagrams, and domain terms in verified source files or primary documentation rather than memory. |

</details>

## Subagents and models

Subagent configs do not pin versioned model slugs. Every subagent inherits the active session model by default. When a task needs a faster or deeper tier, `/corn-stack:corn-mode` reads `~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md` (configured via [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md)) if present, and otherwise falls back to a versionless alias (`flash` or `pro` in Antigravity, `haiku`, `sonnet`, or `opus` in Claude Code, and the session default in Codex).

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

Use one installation method per machine. Installing both a plugin bundle and manual standalone copies loads duplicate skills.

### Antigravity plugin

Install the [`plugin.json`](./plugin.json) bundle to register skills under `/corn-stack:<name>`:

```powershell
agy plugin install https://github.com/YuMingCorn/CornStack
```

### Claude Code marketplace plugin

Register [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) to install the generated `targets/claude` bundle under `/corn-stack:<name>`:

```text
/plugin marketplace add YuMingCorn/CornStack
/plugin install corn-stack@corn-stack-marketplace
```

### Codex (`targets/codex`) and manual copy

Clone the repository and copy the generated Codex bundle (or standalone Antigravity / Claude Code files) into your home directory:

```powershell
git clone https://github.com/YuMingCorn/CornStack.git
cd CornStack
```

| Tool | Source | Destination |
|---|---|---|
| Codex | `targets/codex/agents/*`, `targets/codex/skills/*` | `~/.codex/agents/`, `~/.agents/skills/` |
| Antigravity CLI (manual) | `agents/*`, `skills/*` | `~/.gemini/config/agents/`, `~/.agents/skills/` |
| Claude Code (manual) | `targets/claude/agents/*`, `targets/claude/skills/*` | `~/.claude/agents/`, `~/.claude/skills/` |

Restart the CLI after installation.

## Repository layout

| Path | Contents |
|---|---|
| [`plugin.json`](./plugin.json) | Antigravity plugin manifest for `corn-stack`. |
| [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) | Claude Code marketplace catalog pointing to `./targets/claude`. |
| [`GLOSSARY.md`](./GLOSSARY.md) | Canonical domain terminology for orchestration, diagramming, architecture health, and verification. |
| `agents/` | 7 subagents in Antigravity CLI format. Source of truth. |
| `skills/` | 15 skills in Agent Skills format. Source of truth. |
| `targets/` | Generated Claude Code (`targets/claude/`) and Codex (`targets/codex/`) copies. Do not edit manually. |
| [`build.ps1`](./build.ps1) | Regenerates `targets/` from `agents/`, `skills/`, and `plugin.json`. |
| [`check.ps1`](./check.ps1) | Validates agents, skills, README sync, `targets/`, ASCII-only `.ps1`, manifests, internal links, and layered skill boundaries. |

<details>
<summary>Editing workflow</summary>

1. Edit files under `agents/` or `skills/`.
2. Run `powershell -ExecutionPolicy Bypass -File .\build.ps1`.
3. Update `README.md` and `README.zh-TW.md` together.
4. Run `powershell -ExecutionPolicy Bypass -File .\check.ps1` and confirm it outputs `PASS`.
5. Commit `targets/` with its source files. Scripts require Windows PowerShell 5.1, ASCII-only `.ps1`, and LF line endings (`.gitattributes`).

</details>

## License

[MIT](./LICENSE)
