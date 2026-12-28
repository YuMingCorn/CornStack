**English** | [繁體中文](README.zh-TW.md)

# corn-stack `v0.5.0`

`corn-stack` packages 7 subagents and 28 skills for Antigravity CLI (`agy`), Claude Code, and Codex. It organizes skills in four one-way layers: Mode, Playbooks, Skills, and Principles (defined in [GLOSSARY.md](GLOSSARY.md) and `docs/adr/`).

Edit source files in `agents/` and `skills/`. Run [`build.ps1`](./build.ps1) to generate the Claude Code and Codex outputs in `targets/`.

## Quick start

Pick your CLI tool below. Install one method per machine, because installing both a plugin bundle and manual standalone copies loads duplicate skills. Restart the CLI after installing or updating.

### Antigravity CLI (`agy`)

Install the [`plugin.json`](./plugin.json) bundle:

```powershell
agy plugin install https://github.com/YuMingCorn/CornStack
```

Update to the latest version:

```powershell
agy plugin uninstall corn-stack
agy plugin install https://github.com/YuMingCorn/CornStack
```

Verify with `agy plugin list`, then run:

```text
/corn-stack:setup-corn-stack
/corn-stack:corn-mode verify my changes in src/auth before release
/corn-stack:dogfood bootstrap a project-local verify-<app> skill with geometry, timer, and scale-cliff probes and prove it live
```

### Claude Code

Register [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) and install the `targets/claude` bundle inside a Claude Code session:

```text
/plugin marketplace add YuMingCorn/CornStack
/plugin install corn-stack@corn-stack-marketplace
```

Update to the latest version inside Claude Code:

```text
/plugin marketplace update corn-stack-marketplace
/plugin update corn-stack@corn-stack-marketplace
```

Or update from your terminal with `claude plugin update --scope user`. Then run:

```text
/corn-stack:setup-corn-stack
/corn-stack:corn-mode verify my changes in src/auth before release
/corn-stack:dogfood bootstrap a project-local verify-<app> skill with geometry, timer, and scale-cliff probes and prove it live
```

### Codex

Clone the repository and copy the prebuilt `targets/codex` files into your home directory.

Windows (PowerShell):

```powershell
git clone https://github.com/YuMingCorn/CornStack.git
cd CornStack
New-Item -ItemType Directory -Force "$HOME\.codex\agents", "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force targets\codex\agents\* "$HOME\.codex\agents\"
Copy-Item -Recurse -Force targets\codex\skills\* "$HOME\.agents\skills\"
```

macOS and Linux (Bash):

```bash
git clone https://github.com/YuMingCorn/CornStack.git
cd CornStack
mkdir -p ~/.codex/agents ~/.agents/skills
cp -R targets/codex/agents/* ~/.codex/agents/
cp -R targets/codex/skills/* ~/.agents/skills/
```

Update Codex by running `git pull` inside your cloned repository and repeating the copy commands above. Then run:

```text
$setup-corn-stack
$corn-mode verify my changes in src/auth before release
```

<details>
<summary>Manual standalone copy for Antigravity CLI or Claude Code</summary>

Clone the repository and copy the files for your tool instead of using the plugin installer:

| Tool | Source | Destination |
|---|---|---|
| Antigravity CLI (manual) | `agents/*`, `skills/*` | `~/.gemini/config/agents/`, `~/.agents/skills/` |
| Claude Code (manual) | `targets/claude/agents/*`, `targets/claude/skills/*` | `~/.claude/agents/`, `~/.claude/skills/` |

To update a manual install, run `git pull` and repeat the copy. Standalone installs invoke skills as `/corn-mode` instead of `/corn-stack:corn-mode`.

</details>

## Playbooks and routing

Start with [`/corn-stack:corn-mode`](./skills/corn-mode/SKILL.md) (`/corn-mode` on a standalone install, `$corn-mode` in Codex) and describe what you want in plain language. All arguments are optional. Calling a skill with no arguments triggers auto-detection or a short interactive prompt. For non-trivial work, `/corn-stack:corn-mode` operates coordinator-first: the lead thread plans, dispatches subagents with [`worker.md`](./skills/corn-mode/worker.md), audits diffs and evidence, and summarizes results while keeping raw noise out of the main context. When asked to run unattended, it proceeds autonomously through reversible Two-Way Door local steps and pauses at One-Way Door gates (`git push`, any pull request including draft PRs, protected merges, release tags, destructive deletion, or external config overwrites).

| Task | Route | Output |
|---|---|---|
| Distill repeated friction, run A/B Context-File Ablation, or escalate persistent prose rules into mechanical checks | [`/reflect`](./skills/reflect/SKILL.md) | Sanitized, copy-paste-ready proposal with ablation verdicts (`LIFT` / `SEDIMENT` / `ESCALATE`) |
| Configure per-role subagent model and reasoning effort via interactive options with recommended presets (`small`, `medium`, `large`, or `custom`) | [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) | User-level model and effort config (`corn-stack-models.md`) |
| Analyze underlying principles or test design assumptions | [`/first-principle`](./skills/first-principle/SKILL.md) | Axioms, rebuilt solution, and trade-offs |
| Audit a test suite for AI mock-slop and tautologies | [`/test-slop-audit`](./skills/test-slop-audit/SKILL.md) | Scanner output, Two-Edit Bar classification, and rewrite targets |
| Run full verification and black-box adversarial QA | [`playbooks/verify.md`](./skills/corn-mode/playbooks/verify.md), [`/test-slop-audit`](./skills/test-slop-audit/SKILL.md), and [`/adversarial-qa`](./skills/adversarial-qa/SKILL.md) | Evidence log and binary verdict (`APPROVED` or `REJECTED`) |
| Bootstrap, run, or maintain project-local Scripted Dogfooding for Silent Degradation, time windows, geometry + screenshots, stateful journeys, and Scale Cliffs | [`/dogfood`](./skills/dogfood/SKILL.md) | Project-local `verify-<app>/` skill + Feature Map + executable helpers, live run verdict (`PASS` / `DEGRADED` / `BLOCKED`), and maintenance triage (`CLEAN` / `CHANGED` / `BLOCKED`) |
| Audit static software architecture, hotspots, boundaries, and CI guardrails | [`playbooks/arch-audit.md`](./skills/corn-mode/playbooks/arch-audit.md) and [`/arch-audit`](./skills/arch-audit/SKILL.md) | Read-only S1 to S5 diagnosis, hotspot ranking, S6 migration plan, and optional S7 to S8 refactoring |
| Introduce or evolve `ast-grep` structural rules, YAML Meta-Rules, paired tests, Ratchet baselines, and `AGENTS.md` Rule Ratchet | [`/ast-grep-guard`](./skills/ast-grep-guard/SKILL.md) | `sgconfig.yml`, `rules/{meta,portable,project}/`, paired `rule-tests/`, verified `ast-grep test` + `scan`, local check wiring, and compact `AGENTS.md` guidance |
| Audit an LLM agent harness across inference KV-cache prefix stability, cold-prefix & context-file token economics, prompt/subagent steering, and benchmark grader / eval-lift fidelity | [`/harness-audit`](./skills/harness-audit/SKILL.md) | Read-only Phase 1 to 4 diagnosis, cold Turn-1 `(system + context_files + tools)` metrics, `[F1..F6]` inventory, eval-lift anomaly findings, and optional Phase 5 guardrails |
| Explain back a complex or winding diff in plain language before merge to expose Comprehension Debt | [`/explain-back`](./skills/explain-back/SKILL.md) | Read-only 5-part plain-language walkthrough (`path:line` grounded) and binary gate verdict (`CLEAR` or `GAPS FOUND`) |
| Preflight a high-cost, slow, or large-scale batch task with 2–3 representative Canary Batch samples before fan-out | [`/canary-pilot`](./skills/canary-pilot/SKILL.md) | Single-page inspection preview, projected full-batch cost/time, mandatory HITL sign-off gate, and Bounded Fan-Out with circuit breaker |
| Visualize a codebase or design as architecture, dependency, flowchart, sequence, ERD, state, or class diagrams | [`/create-diagram`](./skills/create-diagram/SKILL.md) | Adaptive multi-subagent static grounding (plus conceptual/proposed mode), lossless SVG and 4K PNG diagrams, interactive offline HTML Diagram Viewer (focus mode, drill-down, filters, tour), Markdown Diagram Guide, verified Mermaid types, and independent visual check |
| Map an unfamiliar domain's terminology and craft a deep-research or requirement prompt | [`/lexicon`](./skills/lexicon/SKILL.md) | Grounded vocabulary map, vocabulary-anchored direction questions, and de-templated deep-research or requirement prompt |
| Drill bottom-up from point to line to plane while maintaining living docs | [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) | Source-grounded answers, evolving Concept Map and Knowledge Frontier, Living Concept Doc (`docs/drill/<topic>.md`), and inline `GLOSSARY.md` sync |
| Write, rewrite, or tighten technical docs, READMEs, RFCs, PR descriptions, or commit messages | [`/doc-write`](./skills/doc-write/SKILL.md) | Source-grounded, unslopped documentation structured by Diataxis mode or scenario-based README blueprint |
| Triage, structure, and sequentially deliver multiple bugs, features, or improvements | [`/triage`](./skills/triage/SKILL.md) | Ordered Batch Plan, per-type Work Item Contracts, Sibling Audit, Gate check, and isolated verification report |
| Implement a scoped feature | [`playbooks/build.md`](./skills/corn-mode/playbooks/build.md) | Plan, code, tests, and independent check |
| Reproduce and fix a bug | [`playbooks/bugfix.md`](./skills/corn-mode/playbooks/bugfix.md) | Failing reproducer, root-cause fix, and passing check |
| Fix a current or past defect, add a deterministic Defect Guard, and run a Revert Proof before restoring green | [`/fix-and-guard`](./skills/fix-and-guard/SKILL.md) | Root-cause fix, executable Defect Guard, verbatim red Revert Proof on temporary revert, and green restoration proof |
| Pause, resume, or report multi-session progress and clean up merged branches or worktrees | [`playbooks/handoff.md`](./skills/corn-mode/playbooks/handoff.md) | Live VCS/PR/CI 4-section status ledger, conflict check, and single concrete next step |
| Optimize speed, cut memory, prune code, add property tests, or prove invariants | [`/forge`](./skills/forge/SKILL.md) | Baseline and final measurements with verified diff |

### Usage examples

Describe the task in plain language. Replace `/corn-stack:` with `$` in Codex:

```text
/corn-stack:setup-corn-stack
/corn-stack:corn-mode verify my changes in src/auth before release
/corn-stack:dogfood bootstrap a project-local verify-<app> skill with geometry, timer, and scale-cliff probes and prove it live
/corn-stack:corn-mode check whether tests/ has fake green or mock-slop tests
/corn-stack:corn-mode audit the architecture and hotspots in src/
/corn-stack:ast-grep-guard introduce ast-grep with YAML Meta-Rules, history-mined boundary rules, Ratchet baselines, and AGENTS.md Rule Ratchet
/corn-stack:harness-audit audit KV-cache prefix stability, tool-schema bloat, and benchmark grader failures in this agent repo
/corn-stack:explain-back walk me through the retry-queue diff in plain language and flag any fragile invariants
/corn-stack:canary-pilot --plan-only migrate all 85 legacy config files to v2 after previewing 3 representative samples
/corn-stack:corn-mode draw a sequence diagram of src/runtime
/corn-stack:lexicon I want the server to drop low-priority traffic before it crashes under heavy load
/corn-stack:drill-with-docs Why does the worker use a channel instead of a queue?
/corn-stack:doc-write rewrite README.md for this CLI repo and strip AI phrasing
/corn-stack:doc-write --drift-audit check docs/ against current code and ADRs for contradictions or obsolete files
/corn-stack:triage --plan-only fix the empty-config crash, add --format json, and deduplicate path helpers
/corn-stack:corn-mode summarize where the last session left off and check which merged branches can be cleaned up
/corn-stack:corn-mode break down the cache invalidation race from first principles
/corn-stack:corn-mode fix the bug where the CLI hangs on Windows when stdin is empty
/corn-stack:fix-and-guard fix the missing-key config bug, add a check that catches it first, prove it fails red on revert, then restore
/corn-stack:corn-mode add dry-run diff preview to the exporter
/corn-stack:corn-mode prune dead code in src/parser without breaking behavior
```

## Rules

`/corn-stack:corn-mode` and [`worker.md`](./skills/corn-mode/worker.md) enforce nine rules backed by the 9 `principle-*` skills:

1. Verify every claim with command output, an exit code, or a diff. Treat code inspection alone as `UNVERIFIED`.
2. Separate implementation from verification. The agent that edits code or drafts a diagram spec does not approve it. Dispatch a fresh `corn-checker` or Breaker subagent.
3. Capture a reproducible baseline before optimizing or refactoring, and re-measure with the same method afterward.
4. Trace a defect to the first invalid state and map boundaries before patching or refactoring; keep diffs minimal.
5. Require tests to fail when observable behavior breaks and pass when internals change without changing behavior.
6. Anchor every claim, symbol, diagram, and domain term in primary source code, active configs, or official docs rather than memory.
7. Scale agent instructions to task shape when authoring or reviewing prompts, subagent instructions, or tool descriptions, keeping project-specific paths and duplicated boilerplate out of the core prefix.
8. Execute reversible local Two-Way Doors directly, and pause with a deterministic diff and compensation path before One-Way Doors (`git push`, any pull request including draft PRs, protected merges, data deletion, outbound side effects, or overwriting external configs).
9. Lock top-level goals, constraints, and boundaries before decomposing complex work, and open progress or closing reports BLUF-first (conclusion -> done, remaining, next step).

## Skills

All 28 skills require manual invocation. Every source `SKILL.md` sets `disable-model-invocation: true` and includes `"Use only when ..."` in its description. Codex targets also include `agents/openai.yaml`.

Invoke a skill with `/corn-stack:<name>` in an Antigravity or Claude Code plugin install, `/name` in a standalone install, or `$name` in Codex. Dependencies point strictly downward from Mode (`/corn-mode`) to Playbooks (5 playbooks in `skills/corn-mode/playbooks/*.md`), to Skills (18 standalone skills), and to Principles (9 reusable principles). Standard Skills and Principles never depend upward on `/corn-mode` or laterally on sibling Skills.

<details>
<summary>All 28 skills (grouped by layer)</summary>

### Mode (1)

| Skill | Supported tools | Function |
|---|---|---|
| [`/corn-mode`](./skills/corn-mode/SKILL.md) | Antigravity CLI, Claude Code, Codex | Entrypoint router (`/corn-stack:corn-mode` in plugin installs) that owns `playbooks/` (`build`, `bugfix`, `verify`, `arch-audit`, `handoff`), enforces coordinator-first delegation and unattended run gates, and coordinates Skills, Principles, and subagents. |

### Skills (18)

| Skill | Supported tools | Function |
|---|---|---|
| [`/adversarial-qa`](./skills/adversarial-qa/SKILL.md) | Antigravity CLI, Claude Code, Codex | Language-agnostic Zero-Trust QA gate with adversarial attack probes, 0-bug Hell-Mode Round 2, and optional 2-round-capped Regression Defense Loop. Outputs binary `APPROVED` or `REJECTED`. |
| [`/arch-audit`](./skills/arch-audit/SKILL.md) | Antigravity CLI, Claude Code, Codex | Language-agnostic architecture health audit (S1 to S8) with natural-language routing, deterministic Hotspot scoring, unified confidence levels, S5 type-escape hatch and suppression debt checks, ADR triggers, Ratchet baselines, expiring waivers, and governance cadence. Bundles stdlib-only [`git_hotspots.py`](./skills/arch-audit/scripts/git_hotspots.py) (`--exclude`, `--boundary-map`, `--since-ref`, `--git-timeout`, rename unification, untruncated totals, `--strict-compare`, `--fail-on-regression`, and strict input and baseline validation), with a `git log` fallback. |
| [`/ast-grep-guard`](./skills/ast-grep-guard/SKILL.md) | Antigravity CLI, Claude Code, Codex | Cross-language `ast-grep` bootstrap and **Rule Ratchet** skill (auto-detects Bootstrap vs. Evolve from `sgconfig.yml`). Initializes `sgconfig.yml`, `rules/{meta,portable,project}/`, and `rule-tests/`, enforces native YAML **Meta-Rules** (rationale + provenance in `message`, inline `# Reason:` on `ignores:`, explicit `severity: error`, AST-debugged on the local CLI per [`meta-rules-and-ast.md`](./skills/ast-grep-guard/references/meta-rules-and-ast.md)), discovers zero-false-positive rules from repo layout and git history, freezes legacy debt with **Ratchet** baselines (pausing before editing production code or sensitive CI workflows), wires local check scripts, and adds compact `AGENTS.md` **Rule Ratchet** guidance per [`rule-discovery-and-integration.md`](./skills/ast-grep-guard/references/rule-discovery-and-integration.md). |
| [`/canary-pilot`](./skills/canary-pilot/SKILL.md) | Antigravity CLI, Claude Code, Codex | Preflight **Canary Batch** gate for high-cost, slow, or large-scale batch operations (media generation, batch evals, multi-file migrations, bulk transforms): runs 2–3 maximally representative samples (common, edge/hard, variant) into an isolated preview, generates a single-page inspection preview with projected full-batch cost/time, pauses at a mandatory HITL sign-off gate, and executes Phase 2 Bounded Fan-Out with a circuit breaker (supports `--plan-only`). |
| [`/create-diagram`](./skills/create-diagram/SKILL.md) | Antigravity CLI, Claude Code, Codex | Unified software diagramming across native types (`arch`, `deps`, `flow`, `seq`, `suite`) and first-class Mermaid types (`erd`, `state`, `class`, `mermaid`), supporting both codebase Static Grounding (`corn-explore`, parallel `corn-search`, pre-render `corn-audit`, repo-relative `path:line` with `--strict` privacy, badge/connector geometry, and `--repo-root` source-anchor lint) and conceptual/proposed design specs. Renders LF-normalized light and dark SVGs, 4K PNGs, offline HTML Diagram Viewers (dependency Focus Mode, cross-tab `drilldown` with breadcrumbs, edge and zone Filter Chips, Guided Tour, fan-in and fan-out, automatic cycle detection, hardened JSON escaping, and URL-encoded `vscode://` links), Markdown Diagram Guides, persisted specs (`--save-spec`), and read-only viewer verification (`--verify-html`) via [`render_diagram.py`](./skills/create-diagram/scripts/render_diagram.py), guided by [`diagram-types.md`](./skills/create-diagram/references/diagram-types.md) and verified with a fresh `corn-checker` against [`review-checklist.md`](./skills/create-diagram/references/review-checklist.md). |
| [`/doc-write`](./skills/doc-write/SKILL.md) | Antigravity CLI, Claude Code, Codex | Writes, rewrites, or tightens technical docs, READMEs, RFCs, PR descriptions, and commit messages grounded in verified repo files, and supports `--drift-audit` to flag doc-vs-code/ADR contradictions and obsolete files before pruning. Combines Diataxis mode discipline, plain sentence rules, an AI-slop catalog ([`unslop-rules.md`](./skills/doc-write/references/unslop-rules.md)), and scenario-based README blueprints ([`readme-blueprints.md`](./skills/doc-write/references/readme-blueprints.md)). |
| [`/dogfood`](./skills/dogfood/SKILL.md) | Antigravity CLI, Claude Code, Codex | Bootstraps (`--init`), runs (`--run`), and maintains (`--maintain`) a project-local **Scripted Dogfooding** skill (`<project-skills>/verify-<app>/`) with a User-POV **Feature Map**, executable helpers, and 5 **Silent Degradation** blind-spot probes (**User-Intent Oracle**, time-window retention/TTLs, programmatic geometry + fresh `corn-checker` screenshots, cross-layer stateful journeys, and realistic **Scale Cliffs**) per [`blind-spot-matrix.md`](./skills/dogfood/references/blind-spot-matrix.md), [`bootstrap-template.md`](./skills/dogfood/references/bootstrap-template.md), and [`maintain-and-run.md`](./skills/dogfood/references/maintain-and-run.md)—with zero product-code edits. |
| [`/drill-with-docs`](./skills/drill-with-docs/SKILL.md) | Antigravity CLI, Claude Code, Codex | User-driven point-to-line-to-plane exploration paired with living documentation (the bottom-up dual of top-down converging interviews). Grounds answers via `corn-explore`, `corn-search`, or `corn-web-research`, corrects false premises with evidence, tracks the **Concept Map** and **Knowledge Frontier**, supports `--doc` Resume Mode and `--no-write`, and syncs a **Living Concept Doc** plus inline `GLOSSARY.md` updates using [`doc-template.md`](./skills/drill-with-docs/references/doc-template.md). |
| [`/explain-back`](./skills/explain-back/SKILL.md) | Antigravity CLI, Claude Code, Codex | Strictly read-only pre-merge **Explain-Back Gate** for complex or winding diffs: restates data flow, core invariants, design trade-offs, edge cases, and explicit unexplained/fragile points in plain language grounded at `path:line`, returning binary `CLEAR` or `GAPS FOUND` to expose **Comprehension Debt**. |
| [`/first-principle`](./skills/first-principle/SKILL.md) | Antigravity CLI, Claude Code, Codex | Separates assumptions into axioms, conventions, and unverified beliefs, then derives a solution from axioms alone. |
| [`/fix-and-guard`](./skills/fix-and-guard/SKILL.md) | Antigravity CLI, Claude Code, Codex | Closes the 3-step defect loop (current defect, `--guard-only`, or `--from-history`): fixes the root cause and Sibling Audit sites, adds the earliest executable Defect Guard (reporting `UNVERIFIED / NO MECHANICAL GUARD` if none is feasible), runs a surgical 1-site Revert Proof (or isolated temporary worktree) rejecting false red and false green, then restores cleanly and confirms `GREEN`. |
| [`/forge`](./skills/forge/SKILL.md) | Antigravity CLI, Claude Code, Codex | Runs measured `speed`, `memory`, `prune`, `props`, `prove`, or `all` engineering passes against a captured baseline. |
| [`/harness-audit`](./skills/harness-audit/SKILL.md) | Antigravity CLI, Claude Code, Codex | Read-only (by default through Phase 4) audit-book for LLM agent harnesses at the runtime boundary between code, inference engines, prompts/tools, context files, and graders—covering cross-workspace Turn-1 KV-cache prefix identity, cold-prefix `(system + context_files + active_tools)` token economics, built-in prompt/subagent `[F1..F6]` coherence, offline real-dataset grader sweeps, eval-lift/ablation anomalies, and optional Phase 5 deterministic guardrails. Complements static code checks in `/arch-audit`. |
| [`/lexicon`](./skills/lexicon/SKILL.md) | Antigravity CLI, Claude Code, Codex | Grounded-by-default two-stage domain translator (read-only). Maps 6 to 15 grouped mechanism-level terms that pass the Search-Hit Test, narrows direction with vocabulary-anchored questions, and crafts a de-templated deep-research or requirement prompt. |
| [`/reflect`](./skills/reflect/SKILL.md) | Antigravity CLI, Claude Code, Codex | Read-only distillation meta-loop that turns repeated friction (`>= 2` hits) or high-cost bugs into sanitized proposals, runs A/B **Context-File Ablation** against `evals/` to prune zero-lift **Sediment**, and escalates persistent prose failures to Tier-1 mechanical enforcement (**Defect Guard**) rather than stacking more text (edits only after approval inside `corn-stack`). |
| [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md) | Antigravity CLI, Claude Code, Codex | Detects available models, tiers, and effort levels, then lets you pick a recommended preset (`small`, `medium`, or `large`) or per-group or per-role model and effort via interactive options. Writes schema-versioned (`# defaults: 1`) `~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md` and omits `effort=` when unsupported or embedded in a concrete slug. |
| [`/test-slop-audit`](./skills/test-slop-audit/SKILL.md) | Antigravity CLI, Claude Code, Codex | Runs [`audit_test_slop.py`](./skills/test-slop-audit/scripts/audit_test_slop.py) against a test directory and classifies violations using [`slop-test-audit.md`](./skills/test-slop-audit/references/slop-test-audit.md). Returns `UNVERIFIED` on empty suites, detects aliased Python mocks, swallowed errors, and JS/TS comment-safe tautologies and empty catches, and flags partial Go and Rust regex coverage. |
| [`/triage`](./skills/triage/SKILL.md) | Antigravity CLI, Claude Code, Codex | Splits raw bug reports, feature requests, and improvements into ordered Work Items governed by [`work-item-contracts.md`](./skills/triage/references/work-item-contracts.md) (reproduce first, root cause, Sibling Audit, regression test, and gate check for bugs). Supports `--plan-only` and `--stop-on-fail`, executes approved items sequentially with isolated verification, and never commits, pushes, or tags without approval. |

### Principles (9)

| Skill | Supported tools | Function |
|---|---|---|
| [`/principle-verify-with-evidence`](./skills/principle-verify-with-evidence/SKILL.md) | Antigravity CLI, Claude Code, Codex | Requires command output, exit code, or diff for every claim, including local fast-CI gate parity, affected integration/E2E checks before pushing, and isolated caches under concurrent tests. Treats inspection alone as `UNVERIFIED`. |
| [`/principle-fresh-independent-review`](./skills/principle-fresh-independent-review/SKILL.md) | Antigravity CLI, Claude Code, Codex | Enforces separation of implementation and verification via a fresh read-only `corn-checker` or Breaker. |
| [`/principle-measure-before-changing`](./skills/principle-measure-before-changing/SKILL.md) | Antigravity CLI, Claude Code, Codex | Requires a reproducible baseline (and end-to-end readiness wall-clock for latency goals) before optimizing speed, memory, or code size. |
| [`/principle-diagnose-before-refactoring`](./skills/principle-diagnose-before-refactoring/SKILL.md) | Antigravity CLI, Claude Code, Codex | Requires root-cause tracing or read-only structural diagnosis before patching or refactoring. |
| [`/principle-test-behavior-not-mocks`](./skills/principle-test-behavior-not-mocks/SKILL.md) | Antigravity CLI, Claude Code, Codex | Enforces Two-Edit Bar tests that fail on broken behavior and survive internal refactors without mocking the SUT. |
| [`/principle-ground-in-source-truth`](./skills/principle-ground-in-source-truth/SKILL.md) | Antigravity CLI, Claude Code, Codex | Grounds claims, symbols, diagrams, and domain terms in verified source files, active configs, or primary documentation rather than memory. |
| [`/principle-proportional-agent-steering`](./skills/principle-proportional-agent-steering/SKILL.md) | Antigravity CLI, Claude Code, Codex | Scales agent instructions to task shape, keeps project-specific paths out of core prompts, references deferred tools only through discovery, and eliminates cross-surface prefix duplication. |
| [`/principle-gate-irreversible-actions`](./skills/principle-gate-irreversible-actions/SKILL.md) | Antigravity CLI, Claude Code, Codex | Executes reversible local **Two-Way Doors** directly while gating **One-Way Doors** (`git push`, any PR incl. draft PRs, protected merges, data deletion, external writes/configs) behind explicit confirmation with a deterministic diff and compensation path. |
| [`/principle-lead-with-structure`](./skills/principle-lead-with-structure/SKILL.md) | Antigravity CLI, Claude Code, Codex | Locks top-level goals, constraints, and boundaries before decomposing complex work, and delivers progress or closing updates BLUF-first (conclusion -> done, remaining, next step). |

</details>

## Subagents and models

Subagent configs do not pin versioned model slugs. Every subagent inherits the active session model by default. When a task needs a faster or deeper tier, `/corn-stack:corn-mode` reads `~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md` (written by [`/setup-corn-stack`](./skills/setup-corn-stack/SKILL.md)) if present. Otherwise it falls back to a versionless alias (`flash` or `pro` in Antigravity, `haiku`, `sonnet`, or `opus` in Claude Code, and the session default in Codex).

<details>
<summary>All 7 subagents</summary>

| Agent | Antigravity tools | Claude Code tools | Role |
|---|---|---|---|
| [`corn-explore`](./agents/corn-explore.md) | `read_file`, `run_command` | `Read, Grep, Glob` | Read-only local lookup for known targets. Returns `path:line`. |
| [`corn-search`](./agents/corn-search.md) | `read_file`, `run_command` | `Read, Grep, Glob` | Read-only local search for cross-file tracing and root-cause lookup. |
| [`corn-web-research`](./agents/corn-web-research.md) | `search_web` | `WebSearch, WebFetch` | Web lookup against primary docs and specs. Cites URL and date. |
| [`corn-audit`](./agents/corn-audit.md) | `read_file`, `run_command` | `Read, Grep, Glob` | Multi-file checklist audit. Reports violations only. |
| [`corn-worker`](./agents/corn-worker.md) | Full tool list | Full tool list | Repetitive batch edits with mechanical checks. Does not write code logic. |
| [`corn-builder`](./agents/corn-builder.md) | Full tool list | Full tool list | Implements scoped code and file edits from a brief. |
| [`corn-checker`](./agents/corn-checker.md) | `read_file`, `run_command`, `manage_task` | `Read, Grep, Glob, Bash` (`disallowedTools: Write, Edit, NotebookEdit`) | Read-only verification against a brief. Returns `PASS` or `FAIL`. |

Tool differences:

- Antigravity CLI loads `agents/*.md` directly and restricts read-only roles by instruction.
- Claude Code loads `targets/claude/agents/*.md` with native `tools` and `disallowedTools` fields and no `model` field.
- Codex loads `targets/codex/agents/*.toml` with no `model` field and restricts tools by instruction.

</details>

## Repository layout

| Path | Contents |
|---|---|
| [`plugin.json`](./plugin.json) | Antigravity plugin manifest for `corn-stack`. |
| [`.claude-plugin/marketplace.json`](./.claude-plugin/marketplace.json) | Claude Code marketplace catalog pointing to `./targets/claude`. |
| [`GLOSSARY.md`](./GLOSSARY.md) | Canonical domain terminology for orchestration, diagramming, domain translation, concept drilling, architecture health, and verification. |
| `agents/` | Source of truth for the 7 subagents in Antigravity CLI format. |
| `skills/` | Source of truth for the 28 skills in Agent Skills format. |
| `evals/` | Lightweight paired eval cases (`evals/<skill>.md`) for on-demand verification of prose skills. Excluded from `targets/`. |
| [`docs/roadmap.md`](./docs/roadmap.md) | 7-theme capability map, rollout waves, and event-driven pruning triggers ([ADR 0004](./docs/adr/0004-distillation-meta-loop.md)). |
| `targets/` | Generated Claude Code (`targets/claude/`) and Codex (`targets/codex/`) copies. Do not edit manually. |
| `tests/` | Zero-mock `unittest` CLI verification suite for the bundled Python scripts, documented `ast-grep` YAML Meta-Rules, and `check.ps1` parity checks (run and self-audited by `check.ps1`). |
| [`build.ps1`](./build.ps1) | Regenerates `targets/` via same-volume staging swap (`-OutDir` supported) with binary-safe companion copy. |
| [`check.ps1`](./check.ps1) | Non-mutating validation of agents, skills, README sync, per-layer count parity across manifests and READMEs, description budgets & anti-enumeration, section-scoped `Principles Index` title parity, `targets/`, recursive ASCII-only `.ps1`, manifests, Claude `argument-hint`, Codex `openai.yaml`, links, layered boundaries, `corn-mode` route coverage, `docs/diagrams/skills-arch.{md,html}` (`--verify-html`), `docs/roadmap.md` coverage, `evals/` ratchet, Python syntax, `tests/`, `audit_test_slop.py --strict`, and VCS ignore hygiene. |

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
