# Bootstrap Template (`<project-skills>/verify-<app>/`)

Use this template during **Bootstrap (`--init`)** to generate a self-contained, project-local verification skill tailored to the target repository. Write for a cold agent reading mid-task: zero placeholders, zero invented commands, and every handle grounded in actual repo source.

## 1. Repo Interview Checklist (Observe Before Asking)

Answer all six items from the repository first; ask the user only what cannot be observed:

1. **Surface:** Primary user-facing surface(s) (`web_ui`, `desktop`, `tui`, `cli`, `http_api`, `library`).
2. **Run:** Exact documented local build/start command, ports, required env vars, migrations, seed data, auth, and how to know the app is *usable* (not merely listening on a port).
3. **Drive:** Existing automation harnesses first (Playwright, Cypress, PTY/expect scripts, curl/HTTP helpers); otherwise pick a minimal native driver matching the repo's own toolchain.
4. **Observe:** Concrete proof outputs (screenshots, programmatic geometry JSON, ARIA/DOM snapshots, PTY transcripts, response bodies, logs, exit codes, storage state diffs).
5. **Isolate:** Whether parallel instances can run safely via disposable data dirs and isolated ports. If not, document the single-instance rule explicitly so future agents never corrupt a user's live session.
6. **Scale Cliffs & Timers:** Real limits, caps, budgets, TTLs, debounce/eviction timers, and viewport breakpoints found in source/config that must anchor the project's **Scale Cliff** fixtures.

If the repo does not build or start as-is, report the exact command and error and stop as `BLOCKED`. If a non-functional missing asset blocks startup (such as an empty static dir or sample config), document it clearly as verification scaffolding and clean it up during teardown.

## 2. Required Directory Layout

Place the generated skill in the repo's active project skill folder (`.agents/skills/verify-<app>/`, `.claude/skills/verify-<app>/`, `.cursor/skills/verify-<app>/`, or `.pi/skills/verify-<app>/`):

```text
<project-skills>/verify-<app>/
├── SKILL.md                  # Launch, Doctor, Drive, Evidence, Cleanup, Helpers
├── features/
│   ├── README.md             # Baseline preconditions, driving conventions, proof rules, feature index
│   └── <feature-slug>.md     # Top 3-5 user-facing features (5 mandatory H2s each)
└── scripts/                  # (or repo's chosen helper path) Executable dogfooding runner(s)
```

## 3. Generated `verify-<app>/SKILL.md` Contract

Include valid YAML frontmatter (`name: verify-<app>` and a `description` naming the app, its surfaces, and when to run it) followed by six grounded sections:

1. **Launch:** Exact command to reach a *usable* state from an empty/disposable data dir (including build, migrations, and realistic seed/scale fixtures), readiness signal, isolation settings, and teardown command. For short-lived CLIs/TUIs, build once and run each drive in its own isolated PTY/temp workspace.
2. **Doctor:** One read-only command answering "is this instance worth driving?" (process alive, expected build/version, port owned by this run, disposable data dir active, auth valid). Run before the first drive and after any unexpected failure.
3. **Drive:** Repo-specific harness commands using stable handles (ARIA roles/names, `data-testid`, prompt strings, routes, CLI flags) instead of fragile pixel coordinates or tab order.
4. **Evidence:** Exact artifact directory (preserved across cleanup) and proof standards:
   - Exercise real user paths—never internal setters or test-only backdoors.
   - Capture action + resulting state + persisted side effects (second read-only view).
   - For UI surfaces, require **both** screenshots and programmatic geometry/overflow checks across desktop and narrow viewports.
   - Verify dry-run/test modes by observing actual side effects (files, network, git refs) rather than trusting flag names.
5. **Cleanup:** Tear down only processes/containers/sessions started by this run (by recorded PID or session ID, never by process name) and delete scratch app data—never delete the evidence directory.
6. **Helpers:** List every executable script with its exact invocation command and expected output format so no cold agent has to reverse-engineer it.

## 4. Generated `features/README.md` & `features/<feature>.md` Contract

`features/README.md` must contain:
- `Baseline preconditions` (isolated URL/port, disposable data dir, realistic baseline + **Scale Cliff** fixtures, `Doctor` check).
- `Driving conventions` (stable handles, literal commands, cleanup preserves proof artifacts).
- `Proof and skip reporting` (action + resulting state + second read, geometry + screenshot for UI, explicit `UNVERIFIED` / `verified-unreachable` reporting with unmet prerequisite).
- `Feature entry contract` and `Features` index linking every sibling file.

Each `features/<feature>.md` starts with an H1 title + one-paragraph user-facing summary, followed by **exactly five H2 sections in this order**:

```markdown
# <Feature Name>

One paragraph describing the user-visible behavior and goal.

## Sub-features
- `<id>` — one-line user-observable behavior.

## How to get to it (user POV)
- Every real user entry point (button, shortcut, URL, CLI command).

## Driving it with <harness>
Preconditions:
- <grounded preconditions, including Doctor check>

- **<Step name>.** <User intent>. Run `<exact command>`. Observe `<observable user-visible result and persisted side effect>`.

## Gotchas
- Real traps, timing quirks, or preconditions that invalidate a naive run. Never weaken a journey to work around missing seed state.

## Blind-Spot Probes
- **User-Intent Oracle / Silent Degradation:** <specific check for leaked internal text, truncation notice, stale indicator, or duplicate output; or `N/A (<reason>)`>.
- **Time Window / Retention:** <specific wait/TTL/eviction check past real timer; or `N/A (<reason>)`>.
- **Geometry & Visual:** <programmatic bounding-box/overflow check + viewport widths + screenshot path; or `N/A (<reason>)`>.
- **Cross-Layer Stateful Journey:** <multi-step trap chain such as open->truncate->save guard or mutate->refresh->selection check; or `N/A (<reason>)`>.
- **Scale Cliff / Asymmetry:** <realistic oversized/high-count/asymmetric fixture threshold and expected graceful behavior; or `N/A (<reason>)`>.
```

Keep implementation internals out of the **Feature Map**: name only user paths, stable handles, required state, commands, and observable proof.

## 5. Live End-to-End Proof Gate (Before Hand-Off)

An unexecuted verification skill is a draft, not a deliverable. Before returning `READY`:

1. Run the generated instructions verbatim: `Launch -> Doctor -> Drive at least 1 mapped feature + at least 1 Blind-Spot Probe (including programmatic geometry/overflow if UI) -> Capture evidence -> Cleanup`.
2. Verify on disk that all proof artifacts survived cleanup and zero stray processes remain.
3. On visual surfaces, dispatch a **fresh read-only `corn-checker`** with the captured screenshots, geometry output, and `User-Intent Oracle` criteria; require `PASS`.
4. Fix any skill/harness defects found and re-run cleanup on every failed attempt. If proved in a stand-in environment (e.g., local stack instead of target host), list every setup step the stand-in performed that the real target will not; those steps remain `UNVERIFIED`.
