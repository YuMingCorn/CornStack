# Five Blind-Spot Dimensions for Scripted Dogfooding

Crash-focused testing suffers from a **dramatic-fault bias**: it hunts for exceptions, HTTP `500`s, and privilege escapes, while missing **Silent Degradation** where the software returns valid responses and `exit 0` yet breaks the real human workflow.

Every project-local verification skill generated or executed by `/dogfood` must evaluate all five dimensions below. Mark any dimension that genuinely does not apply to a feature as `N/A (<reason>)`—never omit it silently.

---

## 1. User-Intent Oracle & Silent Degradation

- **Blind spot:** Valid JSON, HTTP `200`, exit `0`, or a present DOM node passes automated checks even when the user receives wrong, truncated, duplicated, stale, or internal-only output.
- **What to probe:**
  - Read every user-visible message, toast, banner, status bar, and footer after state transitions (including Cancel / Stop / Abort / Error). Verify zero leaked system/LLM instructions, zero duplicated boilerplate lines, and zero stale counters or labels left behind from a previous state.
  - Confirm that read-only, truncated, or partial views display an explicit user-facing notice and disable conflicting destructive actions.
  - Pair every visible confirmation ("Saved", "Deleted", "Synced") with an independent second read from storage or a fresh view.

## 2. Time Dimension (Wait Windows, TTLs & Cross-Turn Retention)

- **Blind spot:** Millisecond request-response tests finish before background timers, debounce intervals, auto-eviction TTLs, polling loops, or streaming timeouts fire.
- **What to probe:**
  - Inspect source code for timers, TTLs, auto-dismiss delays, cooldowns, heartbeat intervals, and cache expirations; design probes that **wait past the real threshold** while observing the live surface.
  - Exercise concurrent human pacing: keep one background task running while inspecting a recently completed item past its eviction window, or pause mid-workflow and resume across turns to verify visible context and controls do not vanish prematurely.

## 3. Geometry & Visual Measurement (Programmatic Layout + Screenshots)

- **Blind spot:** Checking DOM presence, `textContent`, or ARIA trees passes even when buttons are clipped off-screen, long paths overflow cards, modals overlap controls, or TUI panes wrap into unreadable garble.
- **What to probe:**
  - **Web / Desktop UI:** Capture screenshots **and** run programmatic geometry assertions across both standard desktop and narrow/constrained viewports (e.g., `600px` width or minimum supported window size):
    - Interactive controls stay within viewport bounds (`getBoundingClientRect()` inside container and viewport, zero clipping).
    - No unintended horizontal overflow (`scrollWidth <= clientWidth`) on cards, panels, or notifications under long identifiers/paths.
    - No overlapping text or occluded primary action buttons.
  - **CLI / TUI:** Drive inside a real PTY (`ConPTY` / `pty` / `tmux`) at both standard (`120x35`) and cramped (`80x24`) terminal dimensions; capture rendered frames/transcripts and verify status lines, tables, and input prompts remain legible after resize and streaming output.
  - Always have a **fresh read-only `corn-checker`** inspect the captured screenshots or rendered frames alongside the geometry assertion output.

## 4. Cross-Layer Stateful Journeys

- **Blind spot:** Isolated unit or single-endpoint tests miss state-sync bugs across multi-step user journeys spanning UI, client state, API, and persistence.
- **What to probe:**
  - Run full end-to-end stateful loops: `open -> inspect -> mutate -> reload/refresh -> verify active view, selection, and persisted value`.
  - Test **trap transitions**:
    - Open an oversized or read-only/truncated resource -> attempt Save (`Ctrl+S` / Save button) -> verify the app blocks destructive overwrite instead of silently writing truncated content back to disk.
    - Trigger validation, search, filter, or secondary panel actions -> verify navigation and selection stay on the expected item rather than jumping back to a default screen.
    - Cancel or interrupt an in-flight operation -> verify the UI, backend state, and next user action remain consistent.

## 5. Scale Cliffs & Asymmetric Environments

- **Blind spot:** Minimal fixtures (1 KB files, 2 seed records, uniform fast stub backends) never hit real truncation caps, character/token budgets, pagination boundaries, or speed-mismatch starvation.
- **What to probe:**
  - Mine source code and config for hard caps and budgets (max file size, max items, context/character budgets, page limits, worker pools, rate limits) and build realistic **Scale Cliff** fixtures just below, at, and above those thresholds.
  - Verify behavior when budgets saturate: items must not be silently dropped while resetting cooldowns or reporting full coverage.
  - Where the system coordinates heterogeneous components (fast vs. slow backends, large vs. small context windows, multi-tier workers), probe asymmetric latency/capacity ratios (e.g., slow tier holding shared slots or tiny window vs. long cooldown) to surface starvation and boundary inversion.

---

## Surface Coverage Quick Map

| Surface | Primary Real Driver | Mandatory Blind-Spot Focus |
|---|---|---|
| **Web / Electron UI** | Existing Playwright/Cypress harness or headless browser/CDP | All 5 dimensions; programmatic bounding-box/overflow checks at desktop + narrow viewport + fresh visual `corn-checker`. |
| **TUI / Interactive CLI** | Real PTY (`ConPTY` / `pty` / `tmux`) | Dimensions 1, 2, 3 (cramped + resized terminal frames), 4 (interrupt/resume), 5 (large output/files). |
| **HTTP API / Background Service** | Real local server + HTTP client + real storage | Dimensions 1 (silent truncation/stale metadata), 2 (TTLs/cooldowns/polling), 4 (multi-step persistence), 5 (payload/item/concurrency cliffs); mark 3 `N/A (no visual surface)`. |
| **Library / Batch Tool** | Real subprocess on real temp workspace | Dimensions 1 (output fidelity/warnings), 4 (multi-run state/idempotency), 5 (real-size inputs & budgets); mark inapplicable UI dimensions `N/A (<reason>)`. |
