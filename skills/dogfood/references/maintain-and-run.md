# Live Run (`--run`) & Maintain (`--maintain`) Protocol

Use this guide when `<project-skills>/verify-<app>/` already exists. Strictly enforce the **zero product-code edits** boundary in both modes.

---

## Three Non-Negotiable Runtime Invariants

Hold all three invariants across every drive and every failure:

1. **Doctor-gated driving:** Never drive an instance you have not health-checked since it last behaved unexpectedly. Run `Doctor` before the first drive, on every fresh session (for short-lived CLIs/TUIs), and again after any failed drive. When `Doctor` cannot detect a wedged UI state on a healthy process, reset to a known baseline state or relaunch rather than hoping.
2. **Evidence survives teardown:** Confirm captured screenshots, geometry JSON, transcripts, and state diffs exist at their named location *after* cleanup completes. A cleanup that deletes proof fails the run.
3. **Zero leaked residue:** Tear down every process, browser context, PTY, or disposable state created by a drive—even on failed iterations—killing only PIDs/sessions started by this run. For a shared instance, clean only the test residue, never the user's running instance.

---

## Mode A: Live Run (`--run`)

Execute a Minor-Release or feature-level **Scripted Dogfooding** pass using the existing `verify-<app>/` skill:

1. **Load contract:** Read `<project-skills>/verify-<app>/SKILL.md` and `features/README.md` plus the targeted `features/<name>.md` files (all features by default, or the user-specified subset).
2. **Launch & Doctor:** Follow `SKILL.md` `Launch` and `Doctor` verbatim. If startup or `Doctor` fails due to a broken app build, record exact logs and return `RUN: BLOCKED`.
3. **Execute journeys & 5-dimension Blind-Spot Probes:**
   - Run the skill's executable helper script(s) and each mapped feature's driving steps plus all applicable `Blind-Spot Probes` (User-Intent Oracle, Time Window, Geometry & Visual, Cross-Layer Stateful Journey, and Scale Cliffs).
   - Capture raw outputs, exit codes, geometry metrics, and screenshots/transcripts to the documented evidence directory.
   - Record any unreachable path as `verified-unreachable` / `UNVERIFIED` with the exact attempted command and unmet prerequisite.
4. **Independent visual check (visual surfaces):** Dispatch a **fresh read-only `corn-checker`** with the captured screenshots, programmatic geometry report, and each feature's `User-Intent Oracle` / `Blind-Spot Probes` criteria. Any clipped control, text overflow, leaked internal instruction, stale indicator, or garbled frame fails the check.
5. **Cleanup & evidence check:** Run `Cleanup`, verify no launched processes remain, and verify all proof files still exist on disk.
6. **Return verdict:**
   - `RUN: PASS` — every targeted feature and applicable blind-spot probe passed with verbatim evidence, zero `UNVERIFIED` items, and fresh `corn-checker` visual `PASS` (when visual).
   - `RUN: DEGRADED` — one or more **Silent Degradation**, geometry, time-window, stateful, scale-cliff, or functional defects observed (list each with verbatim proof and classify as `Product Regression` vs. `Harness Gap`).
   - `RUN: BLOCKED` — could not complete coverage (environment/startup blocker or unresolved `UNVERIFIED` prerequisite).

---

## Mode B: Maintain (`--maintain`)

Keep `<project-skills>/verify-<app>/` and its **Feature Map** honest as the app evolves. Edit **only** inside `<project-skills>/verify-<app>/` (and its owned helper scripts). Never edit product code.

1. **Index hygiene:** Read `features/README.md` and glob sibling `features/*.md`. Fix missing, extra, duplicate, or dead index links and confirm every feature file includes all 5 H2s (including `Blind-Spot Probes`).
2. **Parallel source wave (read-only):** Dispatch one read-only `corn-search` subagent per feature file concurrently. Each subagent inspects current source code and returns:
   - Feature summary & verified source entry points (`path:line`).
   - Suspected doc/map drift, changed timers/caps/breakpoints (**Scale Cliffs**), or `none`.
   - One concise live-verification recipe.
   Children never drive the app and never edit files.
3. **Reconcile & churn sweep:** Merge overlapping recipes into minimal app states. Spot-check cited drift without re-proving clean claims. Sweep recent git churn for new user-facing routes, commands, or settings missing from `features/` (require a concrete `path:line` before flagging a surface as missing).
4. **Live pass (mandatory even if source looks clean):** The coordinator owns all driving under the three runtime invariants above. Exercise every mapped feature and its `Blind-Spot Probes` at least once.
   - If `Doctor` fails because of skill drift (e.g., renamed flag or port), fix it within edit scope, restart only what the fix invalidated, and retry once before returning `BLOCKED`.
   - On visual surfaces, run a fresh read-only `corn-checker` over the captured screenshots and geometry output.
5. **Triage every discrepancy strictly:**
   - **Doc Drift:** User-POV path, handle, timer, or cap changed legitimately in product code -> update `SKILL.md` / `features/<name>.md`.
   - **Harness Gap:** App works for humans, but the helper script or driver recipe fails -> fix the helper/recipe and **re-drive it live** to prove the fix works.
   - **Product Regression:** App behavior is genuinely broken or silently degraded -> **leave product code untouched**, do not weaken the map, and record verbatim reproduction evidence for the user.
6. **Final teardown & outcome:** Run cleanup after the final drive (including any re-proofs), confirm evidence survives, re-read every edited file inside `<project-skills>/verify-<app>/`, and return:
   - `MAINTAIN: CLEAN` — full source and live coverage passed; nothing needed editing.
   - `MAINTAIN: CHANGED` — proven doc, map, or harness updates applied inside `<project-skills>/verify-<app>/` and re-verified live (list any `Product Regression` separately).
   - `MAINTAIN: BLOCKED` — coverage or live re-proof could not finish; state the exact blocker.
