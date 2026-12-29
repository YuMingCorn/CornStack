# Scenario-based README architecture blueprints

Use this reference when drafting or restructuring a `README.md` (or bilingual `README.md` and `README.zh-TW.md`). Pick **one** primary scenario from the matrix below, verify every command and file path in the repo, and include only the sections that earn their space.

## Scenario selection matrix

| Scenario | Pick when the repository is... | Reader's first question | Expected sections & key details |
|---|---|---|---|
| **1. CLI tool or developer utility (`cli`)** | A command-line binary, script, linter, or code generator | "How do I install it and run one useful command?" | Opener (`input -> output -> problem solved`); `Install` (shortest cmd + min runtime); `Quick start` (1 real cmd + exact expected output or exit code); `Commands and flags` (`Command or flag \| Default \| Behavior`); `Configuration and exit codes` (config file lookup order, env vars, scripted exit codes `0`/`1`/`2`, omit if none); `Development and verification`; `License`. |
| **2. Library or SDK (`library`)** | An importable package published to a registry or consumed by other code | "How do I install it and call the core API in 10 lines?" | Opener (capability, runtime, key guarantee e.g. zero deps/strict typing); `Install` (registry + runtime versions); `Minimal example` (5–15L self-contained, zero hidden setup); `Core concepts and API` (3–6 public entrypoints/types and when to call each, link full docs); `Common recipes` (2–3 real patterns); `Compatibility and versioning` (supported versions, breaking-change policy/`CHANGELOG.md`); `Development and license`. |
| **3. Web app or backend service (`service`)** | A deployable server, API, worker, or frontend application | "How do I boot it locally and see how requests flow?" | Opener (audience, exposed surface, primary responsibility); `Architecture at a glance` (entrypoints, core modules, external stores/queues); `Prerequisites`; `Local development` (numbered `install -> .env -> migrate/seed -> start` ending with readiness check: health URL or expected log line); `Configuration` (`Variable \| Required \| Default \| Purpose`); `Testing and checks`; `Deployment and operations` (build target, entrypoint, health checks, runbooks/ADRs). |
| **4. Plugin, skill, or prompt library (`plugin`)** | An agent plugin, editor extension, or reusable workflow pack | "Which host tools work, how do I install one copy, and what commands exist?" | Opener (host tools, count/nature of components, layer rule); `Quick start` (warn: pick only 1 install method to avoid duplicates; per host tool: install, update, verify, 1 working invocation); `Routing and usage examples` (task-to-command table + 5–10 plain-language prompts); `Components catalog` (grouped by layer/role, collapsed in `<details>`); `Repository layout and editing workflow` (source-of-truth vs generated outputs, build + verify commands); `License`. |
| **5. Monorepo or multi-package workspace (`monorepo`)** | Multiple apps or packages sharing one repo and toolchain | "What lives where, how do I bootstrap, and what are the boundary rules?" | Opener (product/platform + package manager/orchestrator); `Workspace map` (`Path \| Kind \| Responsibility \| Entrypoint or owner`); `Prerequisites and bootstrap` (pin files + one-shot bootstrap); `Common workspace commands` (distinguish full workspace vs affected/changed packages); `Dependency and boundary rules` (allowed import direction + CI guardrails/ADRs); `Adding a package and contributing`. |
| **6. Internal team or ops project (`internal`)** | An internal service, data pipeline, research repo, or infra repo | "Who owns this, what is its status, and where are the runbooks and ADRs?" | Opener (business capability, runtime, lifecycle status `active`/`beta`/`deprecated`); `Ownership and key links` (Owner, Runbook/On-call, ADRs, Dashboards/Alerts); `Prerequisites and access` (VPN, SSO, IAM roles, secrets manager paths); `Common workflows` (3–5 weekly commands: local run, backfill, deploy, rollback, verification); `Architecture and constraints` (upstream producers, downstream consumers, SLAs, invariants); `Troubleshooting` (top recurring failures with verified fixes). |

## Universal README rules

1. **First screen wins:** Within the first 30 lines, state what the project does in one concrete sentence, list hard prerequisites, and show the shortest working install or run path.
2. **Every command must be real:** Copy flags, scripts, and paths from the actual repository (`package.json`, `pyproject.toml`, `Makefile`, `Cargo.toml`, `plugin.json`, or source entrypoints). Never invent commands or options.
3. **Omit empty sections:** If a project has no configuration flags, no public API, or no deployment pipeline, drop that section instead of writing "None yet".
4. **Push depth behind links:** Keep the top-level README focused on orientation and the common path. Link out to `docs/`, `GLOSSARY.md`, `CONTRIBUTING.md`, or ADRs for deep reference and history, or collapse long catalogs in `<details>` blocks.
5. **Keep bilingual READMEs symmetric:** When a repo maintains both `README.md` and `README.zh-TW.md`, put a language switch at the top, keep section order and tables identical, and verify every flag and link in both files.

## Choosing optional add-ons

Add an extra section only when the repository justifies it:

- **Security or privacy boundaries:** add when handling auth, credentials, untrusted input, or offline/no-telemetry guarantees.
- **Migration or upgrade notes:** add when a recent major version changed config or CLI behavior.
- **Benchmarks:** add only when backed by a reproducible command and hardware/environment notes.
- **Troubleshooting:** add only for real recurring issues, never speculative FAQs.
