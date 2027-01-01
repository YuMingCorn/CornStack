**English** | [繁體中文](README.zh-TW.md)

# corn-stack `v0.6.0`

`corn-stack` is a Zero-Python, natural-language library of role-based subagents and reusable skills for Antigravity CLI (`agy`), Claude Code, and Codex. It organizes workflows into four strict one-way layers (`Mode -> Playbooks -> Skills -> Principles`), with shared terms in [GLOSSARY.md](./GLOSSARY.md) and explicit inclusion/exclusion boundaries in [SCOPE.md](./SCOPE.md).

## Quick start

Choose only one installation method per machine, because mixing plugin bundles and manual copies loads duplicate skills. Restart your CLI after installation.

- **Antigravity CLI (`agy`).** Install [`plugin.json`](./plugin.json) with `agy plugin install https://github.com/YuMingCorn/CornStack`. Update by running `agy plugin uninstall corn-stack` and reinstalling. Verify the install with `/corn-stack:corn-help`, `/corn-stack:setup-corn-stack`, or `/corn-stack:corn-mode`.
- **Claude Code.** Register [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) and install `targets/claude` inside a Claude Code session:

```text
/plugin marketplace add YuMingCorn/CornStack
/plugin install corn-stack@corn-stack-marketplace
```

Update inside Claude Code with `/plugin marketplace update corn-stack-marketplace` followed by `/plugin update corn-stack@corn-stack-marketplace`, or run `claude plugin update --scope user` in your terminal. Verify the install with `/corn-stack:corn-help`, `/corn-stack:setup-corn-stack`, or `/corn-stack:corn-mode`.

- **Codex.** Clone the repository and copy `targets/codex` into your home directory:

```powershell
# PowerShell (Bash: mkdir -p ~/.codex/agents ~/.agents/skills && cp -R targets/codex/agents/* ~/.codex/agents/ && cp -R targets/codex/skills/* ~/.agents/skills/)
git clone https://github.com/YuMingCorn/CornStack.git; cd CornStack
New-Item -ItemType Directory -Force "$HOME\.codex\agents", "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force targets\codex\agents\* "$HOME\.codex\agents\"; Copy-Item -Recurse -Force targets\codex\skills\* "$HOME\.agents\skills\"
```

Update by running `git pull` and repeating the copy command. Verify the install with `$corn-help`, `$setup-corn-stack`, or `$corn-mode`.

<details>
<summary>Manual standalone copies for Antigravity CLI or Claude Code</summary>

| CLI tool | Source | Destination | Invocation |
|---|---|---|---|
| Antigravity CLI (manual) | `agents/*`, `skills/*` | `~/.gemini/config/agents/`, `~/.agents/skills/` | `/corn-mode` |
| Claude Code (manual) | `targets/claude/agents/*`, `targets/claude/skills/*` | `~/.claude/agents/`, `~/.claude/skills/` | `/corn-mode` |

</details>

## Architecture

`corn-stack` enforces strict downward dependencies across four layers so standalone skills run independently and playbooks compose them cleanly:

```mermaid
flowchart TD
    Mode["Mode (/corn-mode)"]
    Playbooks["Playbooks (build, bugfix, triage, handoff)"]
    Skills["Standalone Skills (skills/*/SKILL.md)"]
    Principles["Leaf Principles (skills/principle-*/SKILL.md)"]
    Subagents["7 Role Subagents (agents/corn-*.md)"]

    Mode --> Playbooks
    Mode --> Skills
    Mode --> Principles
    Mode -.->|"worker.md dispatch"| Subagents
    Playbooks --> Skills
    Playbooks --> Principles
    Playbooks -.->|"inherit default"| Subagents
    Skills --> Principles
```

| Layer | Location | Dependency rule |
|---|---|---|
| **Mode** | `skills/corn-mode/SKILL.md` | Single-entry intent router and subagent dispatcher. May reference Playbooks, Skills, and Principles. |
| **Playbooks** | `skills/corn-mode/playbooks/*.md` | Multi-stage lifecycles (`build`, `bugfix`, `triage`, `handoff`) owned by Mode. May reference Skills and Principles, never back to Mode. |
| **Skills** | `skills/<name>/SKILL.md` | Standalone specialist workflows with an optional `references/` folder only. No upward or sibling links (`corn-help` is the sole read-only navigation exception). |
| **Principles** | `skills/principle-*/SKILL.md` | Pure leaf axioms with no subdirectories and no cross-skill links. |

Three core constraints hold across the repository:

- **Zero-Python distributed skills.** Files under `skills/` contain zero `.py` files and zero bundled runtime scripts. Skills rely on native shell commands, `git`, Mermaid, and tools installed in the target repo, while repo-root `build.ps1` and `check.ps1` remain deterministic PowerShell scripts.
- **Explicit invocation and role isolation.** Every skill sets `disable-model-invocation: true` (and Codex `allow_implicit_invocation: false`) so nothing loads implicitly from chat prose. Cross-layer routing reads target files directly per [`skills/corn-mode/references/harness-adapter.md`](./skills/corn-mode/references/harness-adapter.md) (never via a `Skill` tool), and seven `corn-*` subagents enforce read-only vs write tool isolation with Non-Forked Fresh Context and versionless `inherit`.
- **Single source of truth.** Edit `agents/`, `skills/`, and `plugin.json`. Generate `targets/claude` and `targets/codex` exclusively via `build.ps1`, and enforce layer boundaries, target-bundle links, size ratchets, YAML safety, `evals/` coverage, and manifest parity via `check.ps1` (including `-SelfTest`, `-CheckLocalPlugin`, and `.github/workflows/check.yml`).

## Routing and usage examples

Start most engineering tasks with [`/corn-mode`](./skills/corn-mode/SKILL.md) (`/corn-stack:corn-mode` in plugin installs, `$corn-mode` in Codex). It dispatches subagents under [`worker.md`](./skills/corn-mode/worker.md), runs reversible local Two-Way Doors directly, and pauses with a deterministic diff and rollback path before One-Way Doors (`git push`, any PR, protected branch merges, destructive deletes, and external config overwrites).

[`/lexicon`](./skills/lexicon/SKILL.md) and [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) stay decoupled from `corn-mode` for standalone domain exploration and learning.

### Playbooks

The four Playbooks live inside `skills/corn-mode/playbooks/` and run through `/corn-mode`:

| Playbook | Scope and key options |
|---|---|
| [`build`](./skills/corn-mode/playbooks/build.md) | End-to-end feature delivery with pointer-only parallel exploration, 4-line Throughput Checkpoint, Canary Batch preflight, design sanity check, non-forked independent verification, and conditional Explain-Back Gate. |
| [`bugfix`](./skills/corn-mode/playbooks/bugfix.md) | Minimal repro, root-cause fix, Sibling Audit, Defect Guard, surgical Revert Proof, and fresh non-forked verification. Supports `--guard-only` and `--from-history`. |
| [`triage`](./skills/corn-mode/playbooks/triage.md) | Splits mixed bugs, features, and improvements into atomic Work Items with parallel read-only grounding and delivers them sequentially with per-item fresh context reset. Supports `--plan-only` and `--stop-on-fail`. |
| [`handoff`](./skills/corn-mode/playbooks/handoff.md) | Applies the 5-option Phase-Boundary Hygiene tree, writes redacted OS-temp portable handoffs with context pointers, enforces anti-redo session pickup, and gates branch or worktree cleanup. |

### Standalone skills

Invoke standalone skills directly when you need a single specialist workflow without full `/corn-mode` orchestration:

| Skill | Function |
|---|---|
| [`/verify`](./skills/verify/SKILL.md) | Pre-release gate covering Pre-Ship Parity, static test-slop audit (`--test-audit`), zero-trust black-box QA with parallel isolated Breakers (`--adversarial`), and Scripted Dogfooding (`--dogfood`). Returns `APPROVED` or `REJECTED`. |
| [`/linus-review`](./skills/linus-review/SKILL.md) | Strict read-only first-principles code, diff, PR, and design review (`--design-only`, `--strict-diff`) with two-axis parallel review on large or spec-backed PRs, 5-level blast-radius evidence ladder, reachability proofs, and one lead Review Verdict. |
| [`/arch-audit`](./skills/arch-audit/SKILL.md) | Language-agnostic architecture diagnosis (S1 to S6 read-only through Phase 3), `git log` hotspot ranking, boundary migration plans, and optional S7 refactoring and S8 CI guardrails after approval. |
| [`/structural-guard`](./skills/structural-guard/SKILL.md) | Tool-adaptive Rule Ratchet that checks repo-native linters first, falls back to `ast-grep`, and enforces paired `valid` and `invalid` tests with one-way `ignores:` baselines. |
| [`/create-diagram`](./skills/create-diagram/SKILL.md) | Static Grounding Mermaid diagrams (`arch`, `deps`, `flow`, `seq`, `erd`, `state`, `class`, `suite`), optional `--render svg|png` via installed CLI tools, and Independent Visual Check. |
| [`/doc-write`](./skills/doc-write/SKILL.md) | Source-grounded docs, READMEs, RFCs, PR descriptions, and commit messages with Diataxis structure, unslop rules, and `--drift-audit`, `--unslop-only`, or `--review-only` modes. |
| [`/lexicon`](./skills/lexicon/SKILL.md) | Read-only domain translator, framing architect, and prompt elevator that maps verified practitioner terms, a Phrasing Bridge, and cognitive lenses into concise engineering, learning, or research prompts and draft-prompt upgrades. |
| [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) | User-driven point-to-line-to-plane exploration of a codebase or technical topic synced to a Living Concept Doc and `GLOSSARY.md` (`--doc`, `--no-write`). |
| [`/forge`](./skills/forge/SKILL.md) | Baseline-measured `speed`, `memory`, `prune`, `props`, `prove`, or `all` engineering passes. |
| [`/reflect`](./skills/reflect/SKILL.md) | Read-only distillation loop with mechanize-first escalation, `SCOPE.md` negative-scope filtering, and blinded position-swapped A/B Context-File Ablation against `evals/` logged in `evals/SCORECARD.md`. |
| [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) | Interactive per-role subagent model and reasoning-effort setup that writes `corn-stack-models.md`. |
| [`/corn-help`](./skills/corn-help/SKILL.md) | Read-only setup checklist, skill and playbook picker, prompting guide, and troubleshooting reference. |

### Example prompts

Use plain language with concrete targets and observable checks:

```text
/corn-mode build token refresh rotation for src/auth. Done check: expired refresh tokens fail reuse tests. Stop before committing.
/corn-mode fix duplicate webhook retries in src/billing. Repro first, fix root cause and siblings, add a Defect Guard and Revert Proof.
/linus-review --strict-diff HEAD~3..HEAD
/verify --test-audit tests/
/arch-audit src/
/lexicon map practitioner terms for distributed cache consistency and cache stampede protection, then craft a research prompt
```

## Components catalog

Expand the section below to inspect every leaf Principle and role-based subagent.

<details>
<summary>Leaf principles and subagents (versionless inherit default)</summary>

| Principle | Rule |
|---|---|
| [`/principle-verify-with-evidence`](./skills/principle-verify-with-evidence/SKILL.md) | Require command output, exit code, or diff after the final edit. Treat code inspection alone as `UNVERIFIED`. |
| [`/principle-fresh-independent-review`](./skills/principle-fresh-independent-review/SKILL.md) | Separate implementation from verification with a fresh read-only `corn-checker` or Breaker. |
| [`/principle-test-behavior-not-mocks`](./skills/principle-test-behavior-not-mocks/SKILL.md) | Require Two-Edit Bar tests that fail on broken behavior and stay green on internal refactors without mocking the SUT. |
| [`/principle-diagnose-before-refactoring`](./skills/principle-diagnose-before-refactoring/SKILL.md) | Trace the root cause or map module boundaries before patching or refactoring. |
| [`/principle-measure-before-changing`](./skills/principle-measure-before-changing/SKILL.md) | Capture a reproducible baseline before optimizing speed, memory, or code size. |
| [`/principle-ground-in-source-truth`](./skills/principle-ground-in-source-truth/SKILL.md) | Anchor claims, symbols, diagrams, and terms in primary source files, active configs, or official docs. |
| [`/principle-first-principles`](./skills/principle-first-principles/SKILL.md) | Separate assumptions into axioms, conventions, and unverified beliefs, then derive solutions from axioms alone. |
| [`/principle-gate-irreversible-actions`](./skills/principle-gate-irreversible-actions/SKILL.md) | Execute local Two-Way Doors directly, and pause with a deterministic diff and rollback path before One-Way Doors. |
| [`/principle-lead-with-structure`](./skills/principle-lead-with-structure/SKILL.md) | Lock top-level goals and boundaries before decomposing work, and open updates BLUF-first. |
| [`/principle-design-around-data`](./skills/principle-design-around-data/SKILL.md) | Shape data structures and module boundaries so special cases disappear into the normal path instead of adding branches or boolean flag traps. |
| [`/principle-earn-every-abstraction`](./skills/principle-earn-every-abstraction/SKILL.md) | Default to "no" on new abstractions, config knobs, parallel paths, and clever constructs until real callers or measured gains earn them. |
| [`/principle-preserve-external-contracts`](./skills/principle-preserve-external-contracts/SKILL.md) | Protect observable External Contracts (public APIs, CLI flags, output and file formats, defaults, and documented behavior) while rewriting internals freely. |

Subagents default to `inherit` with no versioned model slugs. Override per-role tiers with [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md), which writes `~/.claude/rules/corn-stack-models.md` for Claude Code or `~/.agents/corn-stack-models.md` for Antigravity CLI and Codex.

| Agent | Role |
|---|---|
| [`corn-explore`](./agents/corn-explore.md) | Read-only local lookup for known targets (`path:line`). |
| [`corn-search`](./agents/corn-search.md) | Read-only cross-file search for call-path tracing and root-cause discovery. |
| [`corn-web-research`](./agents/corn-web-research.md) | Web lookup against primary documentation and specs with URL and date citations. |
| [`corn-audit`](./agents/corn-audit.md) | Multi-file checklist audit that reports violations only. |
| [`corn-worker`](./agents/corn-worker.md) | Repetitive batch edits with mechanical checks and no code logic. |
| [`corn-builder`](./agents/corn-builder.md) | Implements scoped code and file edits from a brief. |
| [`corn-checker`](./agents/corn-checker.md) | Fresh read-only verifier that returns `PASS` or `FAIL`. |

</details>

## Repository layout and editing workflow

This repository separates editable source definitions from generated target bundles:

| Path | Purpose |
|---|---|
| [`plugin.json`](./plugin.json) | Antigravity CLI plugin manifest and canonical version source. |
| [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) | Claude Code marketplace catalog that points to `./targets/claude`. |
| [`GLOSSARY.md`](./GLOSSARY.md) | Canonical domain vocabulary for modes, playbooks, skills, and verification gates. |
| [`SCOPE.md`](./SCOPE.md) | Public Intake Bar and Explicit Negative Scope (what `corn-stack` deliberately excludes). |
| `agents/` | Source subagent definitions (`corn-*.md`). |
| `skills/` | Source Agent Skills for Mode, Playbooks, standalone Skills, and leaf Principles. |
| `evals/` | On-demand paired eval cases (100% skill/playbook coverage) and [`SCORECARD.md`](./evals/SCORECARD.md) (excluded from `targets/`). |
| `targets/` | Generated Claude Code and Codex bundles. Do not edit manually. |
| [`build.ps1`](./build.ps1) | Cross-platform PowerShell generator for `targets/` from `agents/`, `skills/`, and `plugin.json` (supports `-OutDir` and `-Quiet`). |
| [`check.ps1`](./check.ps1) | Cross-platform non-mutating Architecture Fitness Function (`-SelfTest` runs negative RED -> CAUGHT mutations; `-CheckLocalPlugin` checks local installed plugin drift; CI in [`.github/workflows/check.yml`](./.github/workflows/check.yml)). |

Follow these steps after editing source files:

1. Edit sources under `agents/`, `skills/`, or `plugin.json` (and `.claude-plugin/marketplace.json` when changing version or marketplace metadata).
2. Run `powershell -ExecutionPolicy Bypass -File .\build.ps1`.
3. Update `README.md` and `README.zh-TW.md` together whenever capabilities, flags, or routing change.
4. Run `powershell -ExecutionPolicy Bypass -File .\check.ps1` (and `-SelfTest` when editing validator rules) and confirm `PASS` before committing `targets/` alongside its source files.

## License

[MIT](./LICENSE)
