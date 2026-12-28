---
name: dogfood
description: "Bootstrap, run, and maintain a project-local Scripted Dogfooding skill (<skills>/verify-<app>/) with a User-POV Feature Map, executable helpers, and 5 blind-spot probes (Silent Degradation, time windows, programmatic geometry + screenshots, cross-layer stateful journeys, and Scale Cliffs). Use only when the user types /dogfood."
argument-hint: "[optional --init, --run, --maintain, --explore-only, or feature focus]"
disable-model-invocation: true
---

# Scripted Dogfooding (Project-Local Verification Kit)

Generate, execute, and maintain a project-local verification skill (`<project-skills>/verify-<app>/`) that drives the real built artifact the way a human user does and catches **Silent Degradation** that crash-focused testing misses.

Reply in the user's language while preserving exact file paths, commands, and canonical English terms (`Scripted Dogfooding`, `Silent Degradation`, `User-Intent Oracle`, `Scale Cliff`, `Feature Map`).

## Mode Detection & Options

Locate an existing project-local verification skill (`verify-*/SKILL.md` with Launch/Drive sections and a `features/` map under `.agents/skills/`, `.claude/skills/`, `.cursor/skills/`, or `.pi/skills/` — preferring whichever project skill folder the repo already uses) before choosing a mode:

| Mode / Flag | Trigger | Behavior |
|---|---|---|
| **Bootstrap (`--init`)** | No `verify-*/` exists (or user passes `--init`) | Interview the repo, generate `<project-skills>/verify-<app>/` + `features/` + executable helpers covering the 5 blind-spot dimensions, run a live end-to-end proof, and return `READY` or `BLOCKED`. |
| **Live Run (`--run`)** | `verify-*/` exists and user asks to run / dogfood (or passes `--run`) | Execute the live **Scripted Dogfooding** suite and blind-spot probes, dispatch a fresh read-only `corn-checker` on visual surfaces, and return `PASS`, `DEGRADED`, or `BLOCKED`. |
| **Maintain (`--maintain`)** | `verify-*/` exists and user asks to audit / refresh the map (or passes `--maintain`) | Run a parallel source wave per feature, reconcile drift, execute a live pass, fix only verification skill/map drift, and return `CLEAN`, `CHANGED`, or `BLOCKED`. |
| `--explore-only` | Optional flag | Run read-only exploration and report findings without writing or updating `<project-skills>/verify-<app>/`. |

When `verify-*/` already exists and the user gives no explicit flag, default to **Live Run (`--run`)** (switch to **Maintain** if the request asks to audit or update the verification map).

Load only the references needed for the active branch:

- Read [`references/blind-spot-matrix.md`](references/blind-spot-matrix.md) for the 5 **Silent Degradation** blind-spot dimensions and surface-specific measurement recipes.
- Read [`references/bootstrap-template.md`](references/bootstrap-template.md) during **Bootstrap (`--init`)**.
- Read [`references/maintain-and-run.md`](references/maintain-and-run.md) during **Live Run (`--run`)** or **Maintain (`--maintain`)**.

## Hard Boundaries & Non-Negotiables

1. **Zero product-code edits:** Across `--init`, `--run`, and `--maintain`, edit only `<project-skills>/verify-<app>/` (its `SKILL.md`, `features/`, owned helper scripts, and scratch proof output). Never modify application code to make a run pass, and never weaken a journey or rewrite feature docs to mask a broken app. Classify genuine app defects as **`Product Regression`** with minimal reproduction evidence.
2. **User-Intent Oracle over crash-only checks:** HTTP `200`, valid JSON, exit code `0`, and present DOM nodes are necessary but never sufficient. Every probe verifies that a real user achieves their goal with accurate, legible, untruncated feedback across time, layout geometry, stateful workflows, and realistic **Scale Cliffs**.
3. **Fresh independent visual review:** Whenever a run exercises a visual surface (Web UI, Desktop GUI, or rendered TUI screenshots/frames), dispatch a **fresh read-only `corn-checker`** to inspect the captured screenshots and programmatic geometry report against the **User-Intent Oracle**. The agent that authored or ran the harness never rubber-stamps its own visual proof.
4. **Evidence survives teardown; processes never do:** Kill only PIDs or sessions started by this run (never kill by generic process name). Cleanup removes launched instances and temporary app state while preserving proof artifacts at their documented location, verified on disk after cleanup.
5. **Unverified equals not passed:** Never soften skipped probes, missing preconditions, or stand-in environments into `PASS`. Report every unreachable path as `UNVERIFIED` (or `verified-unreachable`) with the exact attempted command and unmet prerequisite.

## Workflow Summary

### Bootstrap (`--init`)

1. **Interview the repo, not the user:** Inspect build/run scripts, entry points, existing harnesses, and docs (using read-only `corn-explore` / `corn-search` for larger repos) to map **Surface**, **Run**, **Drive**, **Observe**, **Isolate**, and real **Scale Cliffs** (caps, budgets, TTLs, viewport breakpoints, slow/fast backend asymmetry). Ask the user only for facts unobservable in the repo. If the checkout fails to build or start, report the exact failure and stop as `BLOCKED`.
2. **Generate `<project-skills>/verify-<app>/`:** Follow [`references/bootstrap-template.md`](references/bootstrap-template.md) to write:
   - `SKILL.md` with grounded `Launch`, `Doctor`, `Drive`, `Evidence`, `Cleanup`, and `Helpers` (zero placeholders).
   - `features/README.md` plus 3–5 top user-facing `features/<name>.md` files, each containing all 5 required H2s (`Sub-features`, `How to get to it (user POV)`, `Driving it with <harness>`, `Gotchas`, and `Blind-Spot Probes`).
   - At least one executable helper script encoding repeatable checks (including programmatic layout/overflow assertions for UI surfaces and realistic **Scale Cliff** fixtures rather than toy minimal data).
3. **Prove live before handing over:** Execute the generated instructions end-to-end once (`Launch -> Doctor -> Drive >= 1 feature + >= 1 blind-spot probe -> Capture evidence -> Cleanup -> Confirm evidence survives on disk`). On visual surfaces, dispatch a fresh read-only `corn-checker` to inspect the captured screenshots and geometry output. Fix any skill/harness defect and re-run cleanup on failed iterations before returning `READY`.

Done when the generated skill, **Feature Map**, and helpers have passed a live end-to-end proof, evidence survives cleanup, and zero product files were edited.

### Live Run (`--run`) & Maintain (`--maintain`)

Follow [`references/maintain-and-run.md`](references/maintain-and-run.md) in full:

- **`--run`:** Run `Doctor` -> execute the mapped journeys, helper scripts, and 5-dimension `Blind-Spot Probes` -> run independent `corn-checker` visual review on UI/TUI surfaces -> clean up instances while keeping evidence -> emit `PASS`, `DEGRADED`, or `BLOCKED` with verbatim proof and defect triage.
- **`--maintain`:** Check index hygiene -> dispatch parallel read-only source readers per feature (`corn-search`) -> reconcile drift and sweep recent churn for unmapped user-facing surfaces -> execute a live pass under the three safety invariants -> triage strictly into `Doc Drift`, `Harness Gap`, or `Product Regression` -> update only `<project-skills>/verify-<app>/` and re-prove any harness fix live -> emit `CLEAN`, `CHANGED`, or `BLOCKED`.

## Closing Output Contract

1. **Mode & Verdict:** `INIT: READY | BLOCKED`, `RUN: PASS | DEGRADED | BLOCKED`, or `MAINTAIN: CLEAN | CHANGED | BLOCKED`.
2. **Coverage & Blind-Spot Matrix:** features exercised, which of the 5 blind-spot dimensions ran (or explicit `N/A (<reason>)` / `UNVERIFIED (<blocker>)`), and independent `corn-checker` visual verdict when applicable.
3. **Artifacts & Triage:** exact paths of generated/updated skill files and surviving proof artifacts, plus any `Doc Drift`, `Harness Gap`, or `Product Regression` findings with verbatim reproduction evidence.
4. **Verification Hygiene Check:** confirm zero product-code edits, clean instance teardown, and surviving evidence on disk.
