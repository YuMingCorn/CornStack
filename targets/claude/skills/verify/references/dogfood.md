# Scripted Dogfooding (Project-Local Verification Kit)

Generate, execute, and maintain a project-local `<project-skills>/verify-<app>/` kit (under `.agents/skills/`, `.claude/skills/`, `.cursor/skills/`, or `.pi/skills/`) that drives the real built artifact like a human user and catches **Silent Degradation**.

## 1. Mode Selection & Hard Boundaries

Locate an existing `verify-*/SKILL.md` (with Launch/Drive sections) and `features/` map first. Default to `--run` when a kit exists (or `--maintain` if auditing/updating the map), and `--init` when absent:

| Mode / Flag | Behavior & Verdict |
|---|---|
| **`--init`** | Interview repo, generate `<project-skills>/verify-<app>/`, run a live end-to-end proof, and return `INIT: READY \| BLOCKED`. |
| **`--run`** | Run `Doctor`, mapped journeys, helpers, and 5-dimension probes + fresh `corn-checker` visual review; return `RUN: PASS \| DEGRADED \| BLOCKED`. |
| **`--maintain`** | Check index hygiene, run parallel read-only `corn-search` source wave per feature, sweep churn, run live pass, fix only kit drift; return `MAINTAIN: CLEAN \| CHANGED \| BLOCKED`. |
| **`--explore-only`** | Run read-only exploration and report findings without writing or updating `<project-skills>/verify-<app>/`. |

**Hard Boundaries (Non-Negotiable):**

1. **Zero product-code edits:** Edit only `<project-skills>/verify-<app>/` (`SKILL.md`, `features/`, owned helpers, scratch proof). Never alter app code or weaken journeys/docs to hide defects; classify genuine app bugs as `Product Regression`.
2. **Doctor-gated driving:** Run `Doctor` before the first drive, on every fresh short-lived CLI/TUI session, and after any failed drive; reset or relaunch on wedged UI state.
3. **Clean teardown, surviving evidence:** Kill only PIDs or sessions started by this run (never by generic process name), remove scratch app state, and verify proof files survive on disk afterward.
4. **Unverified equals not passed:** Never soften skipped probes or stand-ins into `PASS`; record unreachable paths as `UNVERIFIED` (`verified-unreachable`) with exact attempted command and unmet prerequisite.

## 2. Five Blind-Spot Dimensions (Check All 5; Mark Inapplicable `N/A (<reason>)`)

Crash-focused checks miss **Silent Degradation** where the app returns `200` or exit `0` while failing the real human workflow:

1. **User-Intent Oracle & Silent Degradation:**
   - Read every user-visible banner, toast, status bar, and footer across transitions (including Cancel/Stop/Abort/Error).
   - Verify zero leaked system/LLM instructions, zero duplicated boilerplate, zero stale counters/labels, explicit truncation/read-only notices with conflicting destructive actions disabled, and an independent second storage/view read after confirmations.
2. **Time Dimension (Wait Windows, TTLs & Cross-Turn Retention):**
   - Mine source/config for timers, debounces, TTLs, cooldowns, heartbeat intervals, and auto-eviction delays; **wait past real thresholds** live.
   - Exercise concurrent pacing and pause/resume across turns to confirm visible context and controls persist.
3. **Geometry & Visual Measurement:**
   - *Web / Desktop UI:* Capture screenshots **and** run programmatic geometry assertions (`getBoundingClientRect()` within viewport/container, `scrollWidth <= clientWidth`, zero occluded or overlapping controls) at desktop and narrow viewports (e.g., `600px`).
   - *CLI / TUI:* Drive inside a real PTY (`ConPTY`/`pty`/`tmux`) at standard (`120x35`) and cramped (`80x24`) dimensions, resizing during streaming output.
   - *Independent review:* Dispatch a **fresh read-only `corn-checker`** to inspect captured screenshots/frames alongside geometry output against the **User-Intent Oracle**.
4. **Cross-Layer Stateful Journeys:**
   - Run `open -> inspect -> mutate -> reload -> verify` loops verifying active view, selection, and persisted value.
   - Probe trap transitions: save blocked on oversized/truncated/read-only items, selection/navigation preserved after validation/search/filter, clean post-cancel recovery.
5. **Scale Cliffs & Asymmetric Environments:**
   - Mine source/config hard caps (max file size, item counts, char/token budgets, page limits, worker pools) and build realistic **Scale Cliff** fixtures just below, at, and above thresholds.
   - Probe slow-vs-fast backend asymmetry to surface slot starvation or silently dropped items.

| Surface | Primary Real Driver | Mandatory Focus |
|---|---|---|
| **Web / Desktop UI** | Existing Playwright/Cypress harness or headless CDP | All 5 dimensions + desktop/narrow geometry JSON + fresh `corn-checker`. |
| **TUI / Interactive CLI** | Real PTY (`ConPTY` / `pty` / `tmux`) | Dimensions 1, 2, 3 (cramped + resized frames), 4, 5. |
| **HTTP API / Service** | Real local server + HTTP client + real storage | Dimensions 1, 2, 4, 5 (mark 3 `N/A (no visual surface)`). |
| **Library / Batch Tool** | Real subprocess on temp workspace | Dimensions 1, 4, 5 (mark inapplicable UI dimensions `N/A`). |

## 3. Bootstrap (`--init`) Kit Contract & Live Proof Gate

1. **Interview the repo first** (ask the user only for facts unobservable in source; stop `BLOCKED` if build/start fails):
   - **Surface:** Primary surface(s) (`web_ui`, `desktop`, `tui`, `cli`, `http_api`, `library`).
   - **Run:** Documented build/start command, ports, env vars, migrations, seed data, auth, and usability signal.
   - **Drive:** Existing harness first (Playwright, Cypress, PTY, HTTP client), else minimal native driver.
   - **Observe:** Concrete proof outputs (screenshots, geometry JSON, ARIA/PTY transcripts, logs, storage diffs).
   - **Isolate:** Disposable ports/data dirs, or explicit single-instance warning.
   - **Scale Cliffs & Timers:** Real limits, caps, budgets, TTLs, and viewport breakpoints from source/config.
2. **Generate `<project-skills>/verify-<app>/` (zero placeholders):**
   - `SKILL.md` with valid frontmatter (`name: verify-<app>`, `description`) and grounded `Launch`, `Doctor`, `Drive`, `Evidence`, `Cleanup`, and `Helpers` sections using stable handles (ARIA roles/names, `data-testid`, routes, CLI flags).
   - `features/README.md` (baseline preconditions, driving conventions, proof/skip reporting, feature index) plus 3–5 top user-facing `features/<slug>.md` files, each containing an H1 + summary and **exactly 5 H2s in order**:
     1. `## Sub-features`
     2. `## How to get to it (user POV)`
     3. `## Driving it with <harness>`
     4. `## Gotchas`
     5. `## Blind-Spot Probes` (covering all 5 dimensions or `N/A (<reason>)`)
   - Executable helper script(s) encoding repeatable checks, programmatic layout/overflow assertions for UI, and realistic **Scale Cliff** fixtures.
3. **Prove live before `READY`:** Run `Launch -> Doctor -> Drive >= 1 feature + >= 1 Blind-Spot Probe -> Capture evidence -> Cleanup -> Verify evidence survives on disk`, plus fresh `corn-checker` visual `PASS` if visual. Disclose any stand-in environment steps as `UNVERIFIED`.

## 4. Live Run (`--run`) & Maintain (`--maintain`) Protocols

- **Live Run (`--run`):**
  1. Load `SKILL.md`, `features/README.md`, and targeted `features/*.md`; run `Launch` + `Doctor`.
  2. Execute helper scripts, mapped journeys, and all applicable `Blind-Spot Probes`; capture verbatim proof and mark unreachable paths `UNVERIFIED`.
  3. On visual surfaces, dispatch a **fresh read-only `corn-checker`** over screenshots/frames + geometry output.
  4. Run `Cleanup`, verify zero stray processes and surviving proof on disk, and emit `RUN: PASS | DEGRADED | BLOCKED`.
- **Maintain (`--maintain`):**
  1. Verify `features/README.md` index parity against `features/*.md` and check all 5 H2s.
  2. Dispatch parallel read-only `corn-search` subagents per feature for `path:line` entry points, changed timers/caps/cliffs, and suspected drift; sweep recent git churn for unmapped user-facing surfaces.
  3. Run a mandatory live pass under all runtime invariants + fresh `corn-checker` if visual.
  4. Triage discrepancies strictly: **Doc Drift** (update `SKILL.md`/`features/`), **Harness Gap** (fix helper/recipe and **re-drive live**), **Product Regression** (leave product code and map untouched, attach verbatim MRE).
  5. Run cleanup, confirm evidence on disk, re-read edited kit files, and return `MAINTAIN: CLEAN | CHANGED | BLOCKED`.

## 5. Closing Output Contract

1. **Mode & Verdict:** `INIT: READY | BLOCKED`, `RUN: PASS | DEGRADED | BLOCKED`, or `MAINTAIN: CLEAN | CHANGED | BLOCKED`.
2. **Coverage & Blind-Spot Matrix:** Features exercised, status of all 5 dimensions (or `N/A (<reason>)` / `UNVERIFIED (<blocker>)`), and fresh `corn-checker` visual verdict when applicable.
3. **Artifacts & Triage:** Paths of generated/updated kit files and surviving proof artifacts, plus `Doc Drift`, `Harness Gap`, and `Product Regression` items with verbatim MREs.
4. **Verification Hygiene Check:** Confirm zero product-code edits, clean instance teardown, and surviving evidence on disk.
