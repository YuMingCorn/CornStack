# Scenario-based README architecture blueprints

Use this reference when drafting or restructuring a `README.md` (or bilingual `README.md` and `README.zh-TW.md`). Pick **one** primary scenario from the matrix below, verify every command and file path in the repo, and include only the sections that earn their space.

## Scenario selection matrix

| Scenario | Pick when the repository is... | Reader's first question |
|---|---|---|
| **1. CLI tool or developer utility (`cli`)** | A command-line binary, script, linter, or code generator | "How do I install it and run one useful command?" |
| **2. Library or SDK (`library`)** | An importable package published to a registry or consumed by other code | "How do I install it and call the core API in 10 lines?" |
| **3. Web app or backend service (`service`)** | A deployable server, API, worker, or frontend application | "How do I boot it locally and see how requests flow?" |
| **4. Plugin, skill, or prompt library (`plugin`)** | An agent plugin, editor extension, or reusable workflow pack | "Which host tools work, how do I install one copy, and what commands exist?" |
| **5. Monorepo or multi-package workspace (`monorepo`)** | Multiple apps or packages sharing one repo and toolchain | "What lives where, how do I bootstrap, and what are the boundary rules?" |
| **6. Internal team or ops project (`internal`)** | An internal service, data pipeline, research repo, or infra repo | "Who owns this, what is its status, and where are the runbooks and ADRs?" |

## Universal README rules

1. **First screen wins:** Within the first 30 lines, state what the project does in one concrete sentence, list hard prerequisites, and show the shortest working install or run path.
2. **Every command must be real:** Copy flags, scripts, and paths from the actual repository (`package.json`, `pyproject.toml`, `Makefile`, `Cargo.toml`, `plugin.json`, or source entrypoints). Never invent commands or options.
3. **Omit empty sections:** If a project has no configuration flags, no public API, or no deployment pipeline, drop that section instead of writing "None yet".
4. **Push depth behind links:** Keep the top-level README focused on orientation and the common path. Link out to `docs/`, `GLOSSARY.md`, `CONTRIBUTING.md`, or ADRs for deep reference and history, or collapse long catalogs in `<details>` blocks.
5. **Keep bilingual READMEs symmetric:** When a repo maintains both `README.md` and `README.zh-TW.md`, put a language switch at the top, keep section order and tables identical, and verify every flag and link in both files.

---

## Blueprint 1: CLI tool or developer utility (`cli`)

```markdown
# <tool-name>

<One sentence: what the CLI takes as input, what it produces, and the concrete problem it solves.>

## Install

<Shortest install command per supported package manager or binary release. State minimum runtime version if required.>

## Quick start

<One real command on a realistic input, followed by the exact expected output or exit code.>

## Commands and flags

| Command or flag | Default | Behavior |
|---|---|---|
| `<cmd>` | ... | ... |

## Configuration and exit codes

- Config file path and lookup order (omit if none).
- Environment variables (omit if none).
- Exit codes (`0`, `1`, `2`, etc.) if callers script around them.

## Development and verification

<Exact test, lint, and build commands verified from the repo.>

## License
```

## Blueprint 2: Library or SDK (`library`)

```markdown
# <package-name>

<One sentence: what capability the library provides, target language or runtime, and key guarantee (e.g., zero dependencies, strict typing).>

## Install

<Registry install command and supported runtime versions.>

## Minimal example

<Self-contained 5 to 15 line snippet that compiles and runs with zero hidden setup.>

## Core concepts and API

<Short table or list of the 3 to 6 public entrypoints, types, or functions and when to call each. Link to full API docs for exhaustive reference.>

## Common recipes

<2 to 3 concrete real-world patterns: error handling, configuration, streaming, or async usage.>

## Compatibility and versioning

<Supported language versions, breaking-change policy, or link to CHANGELOG.md.>

## Development and license
```

## Blueprint 3: Web app or backend service (`service`)

```markdown
# <service-name>

<One sentence: who uses the service, what it exposes (HTTP API, UI, worker), and its primary responsibility.>

## Architecture at a glance

<Compact component list or link to architecture diagram: entrypoints, core modules, external stores or queues.>

## Prerequisites

<Exact runtime versions, local databases or containers, and required external credentials.>

## Local development

1. Install dependencies (`<exact command>`).
2. Configure environment (`cp .env.example .env`).
3. Run migrations or seed data if needed (`<exact command>`).
4. Start the service (`<exact command>`) and confirm readiness (`<health URL or expected log line>`).

## Configuration

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `<ENV_VAR>` | Yes or No | ... | ... |

## Testing and checks

<Exact unit, integration, lint, and typecheck commands.>

## Deployment and operations

<Build target, runtime entrypoint, health checks, or link to runbooks and ADRs.>
```

## Blueprint 4: Plugin, skill, or prompt library (`plugin`)

```markdown
# <plugin-name>

<One sentence: supported host tools, count and nature of packaged components, and architecture rule if applicable.>

## Quick start

<State clearly if users must pick only one install method to avoid duplicate loading.>

### <Host tool 1>
<Install command, update command, verify command, and one working invocation.>

### <Host tool 2>
<Install command, update command, verify command, and one working invocation.>

## Routing and usage examples

<Task-to-command routing table plus 5 to 10 realistic plain-language invocations.>

## Components catalog

<Group by layer or role. Collapse large catalogs inside `<details>` so the landing page stays scannable.>

## Repository layout and editing workflow

<Source-of-truth folders vs. generated outputs, build command, and verification command.>

## License
```

## Blueprint 5: Monorepo or multi-package workspace (`monorepo`)

```markdown
# <workspace-name>

<One sentence: what product or platform the monorepo builds and what package manager or build orchestrator it uses.>

## Workspace map

| Path | Kind | Responsibility | Entrypoint or owner |
|---|---|---|---|
| `apps/...` | App | ... | ... |
| `packages/...` | Library | ... | ... |

## Prerequisites and bootstrap

<Tool versions (pin file reference) and exact one-shot bootstrap commands.>

## Common workspace commands

| Task | Command | Scope |
|---|---|---|
| Build all | `<cmd>` | Full workspace |
| Test affected | `<cmd>` | Changed packages |
| Lint and typecheck | `<cmd>` | Full workspace |

## Dependency and boundary rules

<Allowed import direction between apps and packages, plus link to CI guardrails or ADRs.>

## Adding a package and contributing

<Checklist or link to CONTRIBUTING.md.>
```

## Blueprint 6: Internal team or ops project (`internal`)

```markdown
# <project-name>

<One sentence: business capability, runtime environment, and current lifecycle status (active, beta, deprecated).>

## Ownership and key links

- **Owner:** `<team or handle>`
- **Runbook / On-call:** `<link>`
- **Architecture & ADRs:** `<link>`
- **Dashboards / Alerts:** `<link>`

## Prerequisites and access

<VPN, SSO, IAM roles, secrets manager paths, and local tooling required before first run.>

## Common workflows

<Exact commands for the 3 to 5 tasks engineers run weekly: local run, backfill, deploy, rollback, or verification.>

## Architecture and constraints

<Short map of upstream producers, downstream consumers, SLAs, and non-obvious invariants.>

## Troubleshooting

<Top recurring failure modes with exact symptoms and verified fixes.>
```

## Choosing optional add-ons

Add an extra section only when the repository justifies it:

- **Security or privacy boundaries:** add when handling auth, credentials, untrusted input, or offline/no-telemetry guarantees.
- **Migration or upgrade notes:** add when a recent major version changed config or CLI behavior.
- **Benchmarks:** add only when backed by a reproducible command and hardware/environment notes.
- **Troubleshooting:** add only for real recurring issues, never speculative FAQs.
