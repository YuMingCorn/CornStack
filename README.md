**English** | [繁體中文](README.zh-TW.md)

# corn-stack `v0.6.0`

`corn-stack` is a Zero-Python, pure natural-language stack of role-based subagents and reusable skills for Antigravity CLI (`agy`), Claude Code, and Codex. It organizes workflows into four strict one-way layers (`Mode -> Playbooks -> Skills -> Principles`), defined in [GLOSSARY.md](./GLOSSARY.md) and [ADR 0005](./docs/adr/0005-zero-python-lean-core.md).

## Quick Start

Install one method per machine (mixing plugin bundles and manual copies loads duplicate skills), then restart your CLI.

- **Antigravity CLI (`agy`)** — install [`plugin.json`](./plugin.json) via `agy plugin install https://github.com/YuMingCorn/CornStack`, update with `agy plugin uninstall corn-stack` + reinstall, and run `/corn-stack:setup-corn-stack` or `/corn-stack:corn-mode`.
- **Claude Code** — register [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) and install `targets/claude` inside a session:

```text
/plugin marketplace add YuMingCorn/CornStack
/plugin install corn-stack@corn-stack-marketplace
```

Update inside Claude Code via `/plugin marketplace update corn-stack-marketplace` then `/plugin update corn-stack@corn-stack-marketplace` (or `claude plugin update --scope user`).

- **Codex** — clone the repo and copy `targets/codex` into your home directory, then invoke `$setup-corn-stack` or `$corn-mode` (update via `git pull` + repeat copy):

```powershell
# PowerShell (Bash: mkdir -p ~/.codex/agents ~/.agents/skills && cp -R targets/codex/agents/* ~/.codex/agents/ && cp -R targets/codex/skills/* ~/.agents/skills/)
git clone https://github.com/YuMingCorn/CornStack.git; cd CornStack
New-Item -ItemType Directory -Force "$HOME\.codex\agents", "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force targets\codex\agents\* "$HOME\.codex\agents\"; Copy-Item -Recurse -Force targets\codex\skills\* "$HOME\.agents\skills\"
```

<details>
<summary>Manual standalone copy for Antigravity CLI or Claude Code</summary>

| Tool | Source | Destination | Invocation |
|---|---|---|---|
| Antigravity CLI (manual) | `agents/*`, `skills/*` | `~/.gemini/config/agents/`, `~/.agents/skills/` | `/corn-mode` |
| Claude Code (manual) | `targets/claude/agents/*`, `targets/claude/skills/*` | `~/.claude/agents/`, `~/.claude/skills/` | `/corn-mode` |

</details>

## Playbooks & Skills

Start with [`/corn-mode`](./skills/corn-mode/SKILL.md) (`/corn-stack:corn-mode` in plugin installs, `$corn-mode` in Codex). It operates coordinator-first using [`worker.md`](./skills/corn-mode/worker.md), running reversible local Two-Way Doors automatically while gating One-Way Doors (`git push`, any PR, protected merges, destructive deletes, external config overwrites). It owns Playbooks: [`build`](./skills/corn-mode/playbooks/build.md) (scoped plan, canary check, explain-back, implementation), [`bugfix`](./skills/corn-mode/playbooks/bugfix.md) (repro, root-cause fix, Defect Guard & Revert Proof), [`triage`](./skills/corn-mode/playbooks/triage.md) (batch split and sequential delivery), and [`handoff`](./skills/corn-mode/playbooks/handoff.md) (live VCS/PR/CI ledger and cleanup).

All skills enforce `disable-model-invocation: true` and strict downward dependencies (`Mode -> Playbooks -> Skills -> Principles`). [`/lexicon`](./skills/lexicon/SKILL.md) and [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) stay cleanly decoupled for domain exploration and learning.

| Skill | Function |
|---|---|
| [`/verify`](./skills/verify/SKILL.md) | Pre-release verification combining test-slop audit, scripted live dogfooding, and zero-trust black-box QA (`APPROVED` / `REJECTED`). |
| [`/linus-review`](./skills/linus-review/SKILL.md) | Strict read-only first-principles code, diff, PR, and design review with reachability proofs and single lead **Review Verdict**. |
| [`/arch-audit`](./skills/arch-audit/SKILL.md) | Read-only architecture diagnosis (S1–S5), `git log` hotspot ranking, boundary migration plans, and optional S7–S8 refactoring. |
| [`/structural-guard`](./skills/structural-guard/SKILL.md) | Tool-adaptive **Rule Ratchet**: discovers repo-native linters/checkers first and falls back to `ast-grep` for AST boundary rules. |
| [`/create-diagram`](./skills/create-diagram/SKILL.md) | Static-grounded native Mermaid diagrams (`arch`, `deps`, `flow`, `seq`, `erd`, `state`, `class`) with independent visual review. |
| [`/doc-write`](./skills/doc-write/SKILL.md) | Source-grounded docs, READMEs, RFCs, PRs, and `--drift-audit` checks using Diataxis structure and unslop rules. |
| [`/lexicon`](./skills/lexicon/SKILL.md) | Read-only domain translator, framing architect, and prompt elevator mapping verified terms and novice-to-practitioner phrasing into high-leverage engineering, learning, or research prompts (and draft-prompt upgrades). |
| [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) | User-driven point-to-line-to-plane codebase exploration synced to a living concept doc and `GLOSSARY.md`. |
| [`/forge`](./skills/forge/SKILL.md) | Baseline-measured `speed`, `memory`, `prune`, `props`, `prove`, or `all` engineering passes. |
| [`/reflect`](./skills/reflect/SKILL.md) | Read-only distillation loop with A/B context-file ablation and escalation of repeated prose rules to mechanical checks. |
| [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) | Interactive per-role subagent model and reasoning-effort setup (`corn-stack-models.md`). |
| [`/corn-help`](./skills/corn-help/SKILL.md) | Read-only usage guide, skill/playbook picker, setup checklist, and troubleshooting reference. |

<details>
<summary>Leaf Principles and Subagents (versionless inherit default)</summary>

| Principle | Rule |
|---|---|
| [`/principle-verify-with-evidence`](./skills/principle-verify-with-evidence/SKILL.md) | Require command output, exit code, or diff; treat inspection alone as `UNVERIFIED`. |
| [`/principle-fresh-independent-review`](./skills/principle-fresh-independent-review/SKILL.md) | Separate implementation from verification via a fresh read-only `corn-checker` or Breaker. |
| [`/principle-test-behavior-not-mocks`](./skills/principle-test-behavior-not-mocks/SKILL.md) | Require Two-Edit Bar tests that fail on broken behavior and survive internal refactors without mocking the SUT. |
| [`/principle-diagnose-before-refactoring`](./skills/principle-diagnose-before-refactoring/SKILL.md) | Trace root cause or map structural boundaries before patching or refactoring. |
| [`/principle-measure-before-changing`](./skills/principle-measure-before-changing/SKILL.md) | Capture a reproducible baseline before optimizing speed, memory, or code size. |
| [`/principle-ground-in-source-truth`](./skills/principle-ground-in-source-truth/SKILL.md) | Ground claims, symbols, diagrams, and terms in primary source files, active configs, or official docs. |
| [`/principle-first-principles`](./skills/principle-first-principles/SKILL.md) | Separate assumptions into axioms, conventions, and unverified beliefs, then derive solutions from axioms alone. |
| [`/principle-gate-irreversible-actions`](./skills/principle-gate-irreversible-actions/SKILL.md) | Execute local Two-Way Doors directly; pause with a deterministic diff and rollback path before One-Way Doors. |
| [`/principle-lead-with-structure`](./skills/principle-lead-with-structure/SKILL.md) | Lock top-level goals and boundaries before decomposing work; open updates BLUF-first. |
| [`/principle-design-around-data`](./skills/principle-design-around-data/SKILL.md) | Shape data structures and module boundaries so special cases disappear into the normal path instead of adding branches or flag traps. |
| [`/principle-earn-every-abstraction`](./skills/principle-earn-every-abstraction/SKILL.md) | Default to "no" on new abstractions, config knobs, parallel paths, and clever constructs until real callers or measured gains earn them. |
| [`/principle-preserve-external-contracts`](./skills/principle-preserve-external-contracts/SKILL.md) | Protect observable public APIs, CLI flags, output/file formats, defaults, and documented behavior while rewriting internals freely. |

Subagents default to `inherit` with no versioned model slugs; override tiers via [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) (`~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md`).

| Agent | Role |
|---|---|
| [`corn-explore`](./agents/corn-explore.md) | Read-only local lookup for known targets (`path:line`). |
| [`corn-search`](./agents/corn-search.md) | Read-only cross-file search for tracing and root-cause discovery. |
| [`corn-web-research`](./agents/corn-web-research.md) | Web lookup against primary documentation and specs with URL and date citations. |
| [`corn-audit`](./agents/corn-audit.md) | Multi-file checklist audit; reports violations only. |
| [`corn-worker`](./agents/corn-worker.md) | Repetitive batch edits with mechanical checks; no code logic. |
| [`corn-builder`](./agents/corn-builder.md) | Implements scoped code and file edits from a brief. |
| [`corn-checker`](./agents/corn-checker.md) | Fresh read-only verifier returning `PASS` or `FAIL`. |

</details>

## Repository Layout & Editing Workflow

| Path | Purpose |
|---|---|
| [`plugin.json`](./plugin.json) / [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) | Antigravity plugin manifest and Claude Code marketplace catalog (`./targets/claude`). |
| [`GLOSSARY.md`](./GLOSSARY.md) / [`docs/adr/`](./docs/adr/) | Canonical domain glossary and Architecture Decision Records ([ADR 0005](./docs/adr/0005-zero-python-lean-core.md)). |
| `agents/` / `skills/` / `evals/` | Source subagents (`corn-*.md`), Agent Skills, and on-demand skill evals (excluded from `targets/`). |
| `targets/` | Generated Claude Code and Codex bundles; never edit manually. |
| [`build.ps1`](./build.ps1) / [`check.ps1`](./check.ps1) | Regenerates `targets/` (`-OutDir` supported) and validates manifests, `openai.yaml`, layer boundaries, links, and parity. |

1. Edit sources under `agents/` or `skills/`.
2. Run `powershell -ExecutionPolicy Bypass -File .\build.ps1`.
3. Update `README.md` and `README.zh-TW.md` together.
4. Run `powershell -ExecutionPolicy Bypass -File .\check.ps1` and confirm `PASS` before committing `targets/` with its sources.

## License

[MIT](./LICENSE)
