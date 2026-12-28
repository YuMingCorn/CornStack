# Playbook: Code Verification (Checker + Test Slop Audit + Adversarial QA)

Use when verifying a branch, PR, feature, CLI, API, library, or test suite before calling it done.

## Steps

1. **Define target boundary & pre-ship parity.** Identify the real public surface (CLI binary, HTTP endpoint, library API, script, or git diff range) and exact build/run command. Dispatch `corn-explore` (`flash`) if test paths or entrypoints are unclear.
   - **Mirror fast CI gates locally:** inspect the repo's CI pipeline definitions and run every fast local-capable static, lint, type, and architecture-guardrail gate with the exact same command and config. Use an ephemeral runner if a tool is missing locally, or mark that gate `UNVERIFIED`; never skip it silently.
   - **Run affected integration/E2E suites before pushing:** whenever a change modifies public CLI/UI entrypoints, keybindings, default configuration, protocols, or cross-process boundaries, run the targeted local integration/E2E tests covering that surface before pushing—never use slow remote CI as an edit-debug loop.
   - **Verify test-runner isolation under concurrency:** when tests spawn external build, lint, or type-check subprocesses, confirm each invocation writes to an isolated temporary cache or output directory rather than a shared repository cache that parallel workers can corrupt.
   - **Check VCS ignore hygiene:** verify ignore rules are not silently hiding new or modified files inside tracked source roots (e.g., `git status --ignored -s <source-roots>`).
2. **Choose depth by risk and verification cadence:**

   | Verification Layer | Best At Catching | Typical Cadence |
   |---|---|---|
   | **Deterministic CI / Local Gates** (`check`, unit/property tests, static & AST rules) | Concurrency races, data loss, auth bypasses, locked regressions | Every commit / CI run |
   | **Adversarial QA** (`../../adversarial-qa/SKILL.md`) | Hostile input injection, path traversal, privilege escalation, mid-flight crashes | Security, parser, concurrency, or boundary changes |
   | **Scripted Dogfooding** (`../../dogfood/SKILL.md` + project-local `verify-<app>/`) | Silent Degradation, layout clipping/overflow, TTL/wait-window eviction, cross-layer state traps, Scale Cliffs | Before every Minor Release or major UX/TUI/stateful change |

   - **Tier 1 — Standard check (small/scoped change):** dispatch a fresh `corn-checker` (`inherit`) with `worker.md`, the brief, diff scope, and commands to run real tests and boundary probes.
   - **Tier 2 — Test-suite quality audit only:** follow `../../test-slop-audit/SKILL.md` in full.
   - **Tier 3 — Hostile release gate (default for `verify` / pre-release / untrusted AI code):** run both skills in order:
     1. `../../test-slop-audit/SKILL.md` (any unaddressed critical slop violation blocks `APPROVED`).
     2. `../../adversarial-qa/SKILL.md` with fresh read-only Breaker subagent(s) (`worker.md`).
   - **Tier 4 — Scripted Dogfooding gate (Minor Release / UX, TUI, stateful, or scale-facing changes):** run `../../dogfood/SKILL.md` (`--init` to bootstrap `<project-skills>/verify-<app>/` if absent, `--run` for live verification with independent `corn-checker` visual review, or `--maintain` after route/UI refactors).
   - **Conditional Explain-Back Gate (complex or detoured diffs):** When the verified diff spans non-trivial cross-module state/concurrency logic, emerged from `>= 2` winding fix rounds, or appears opaque to review, run `../../explain-back/SKILL.md` (read-only). A `GAPS FOUND` verdict blocks merge readiness until the surfaced comprehension debt is retired.
3. **Fix loop (only when asked to fix until clean, max 2 rounds):**
   - Pass `REJECTED` forensics and slop findings to `corn-builder` (`inherit`) with `worker.md` running `../../adversarial-qa/references/probes/defense-remediation.md`.
   - Dispatch a **fresh** Breaker / `corn-checker` to re-run `../../test-slop-audit/SKILL.md` and `../../adversarial-qa/SKILL.md` on touched boundaries.
   - Cap auto-remediation at **2 rounds**. If round 2 still returns `REJECTED` / `FAIL` (or two fixes share one failing premise), stop, invoke `../../first-principle/SKILL.md` to test the premise, and surface the remaining defects plainly.

## Done when

A fresh read-only verifier returns a binary verdict (`APPROVED`/`PASS` or `REJECTED`/`FAIL`) backed by raw command output, exit codes, zero unverified claims passed silently, and any unmet or skipped items listed explicitly as known limitations.
