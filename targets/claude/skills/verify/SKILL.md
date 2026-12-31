---
name: verify
description: "Unified zero-Python verification gate: static test-slop audit (--test-audit), Zero-Trust adversarial E2E probes (--adversarial), scripted dogfooding (--dogfood), and pre-ship parity checks under strict PASS/FAIL/UNVERIFIED evidence."
argument-hint: "[optional --test-audit, --adversarial, --dogfood, or target path]"
disable-model-invocation: true
---

# Verify (Zero-Trust Release & Quality Gate)

Verify test suites, real built artifacts, and user-facing workflows before trusting any claim. Reply in the user's language while preserving exact file paths, commands, verdicts, and canonical terms (`Two-Edit Bar`, `Evidence Contract`, `Breaker`, `Builder`, `Silent Degradation`, `User-Intent Oracle`, `Scale Cliff`).

## Mode Router

Route by explicit flag, or execute the **Default Risk-Based Release Gate** when no flag is passed:

| Mode / Flag | Load Reference | Scope |
|---|---|---|
| `--test-audit` | [`references/test-audit.md`](references/test-audit.md) | Read-only native static audit of test files for mock-slop, spies, tautologies, and swallowed errors using the **Two-Edit Bar**. |
| `--adversarial` | [`references/adversarial.md`](references/adversarial.md) | Zero-Trust black-box E2E gate against the real built artifact with 6 attack classes, 0-bug Hell-Mode Round 2, and optional 2-round **Regression Defense Loop**. |
| `--dogfood` (`--init` \| `--run` \| `--maintain` \| `--explore-only`) | [`references/dogfood.md`](references/dogfood.md) | Project-local **Scripted Dogfooding** kit (`<project-skills>/verify-<app>/`) catching **Silent Degradation** across 5 blind-spot dimensions. |
| *(no flag)* Default gate | Load only matching references | Risk-based release verification combining **Pre-Ship Parity**, test audit, live adversarial probes, and dogfooding where applicable. |

### Default Risk-Based Release Gate

When invoked without a mode flag:

1. Inspect workspace changes, test directories, runnable build artifacts, and any existing `<project-skills>/verify-*/` kit.
2. Ask **one concise question** only if multiple independent runnable targets exist and the primary target is ambiguous.
3. Run **Pre-Ship Parity Rules** first so local checks match CI before heavier runtime suites run.
4. Load and run `--test-audit` when tests or application logic changed, `--adversarial` probes scaled to boundary risk against the built artifact, and `--dogfood` when a user-facing UI/TUI/CLI or `verify-*/` kit applies.

## Pre-Ship Parity Rules

Run these checks alongside release verification before returning `PASS` or `APPROVED`:

1. **Mirror fast local CI gates:** Execute the repository's unified local check, lint, typecheck, and build commands verbatim rather than partial subsets.
2. **Affected integration & E2E suites:** Run real integration and E2E suites covering modified boundaries without mocks or skipped cases.
3. **Test-runner cache isolation:** Verify tests pass cleanly without relying on stale caches (`--no-cache`, fresh temp dirs, isolated ports/data dirs, clean cold restart).
4. **VCS ignore hygiene:** Inspect `git status` and ignore rules (`.gitignore`) to confirm required files are tracked and scratch artifacts or secrets are neither leaked nor silently hidden.

## Strict Evidence Contract

Every verification claim requires a live, reproducible record (`PASS` | `FAIL` | `UNVERIFIED`):

- **Verbatim output only:** Attach the exact executed command/action and unmodified stdout, stderr, exit code, or state diff. Never extrapolate, paraphrase, or fabricate output.
- **`UNVERIFIED` equals `FAIL`:** Code reading alone, skipped checks, unreachable dependencies, mocked SUTs, or partial coverage are `UNVERIFIED` and block approval at the gate.
- **No silent softening:** Report every unexecuted check or unmet precondition explicitly with the attempted command and exact blocker.

## Fresh Independent Verifier Rule

- **Read-only non-forked Breaker isolation:** Live adversarial verification and visual inspection require a **fresh, non-forked** read-only verifier (`corn-checker` or fresh **Breaker**) with zero shared implementation or parent-thread context.
- **No self-approval:** An agent that authored code, fixed a defect, or built or ran a dogfooding harness never issues the final `PASS` or visual approval on its own work.
- **Role boundary:** Read-only verifiers never edit production code or weaken probes; builders only implement root-cause fixes and zero-mock regression tests for fresh re-verification.

## Reference Routing

Load only the reference file(s) needed for the active branch:

- Static suite audit -> [`references/test-audit.md`](references/test-audit.md)
- Live adversarial E2E gate -> [`references/adversarial.md`](references/adversarial.md)
- User-POV scripted dogfooding -> [`references/dogfood.md`](references/dogfood.md)

## Closing Output Contract

Deliver four structured sections:

1. **Mode & Verdict:** Explicit strict verdict (`CLEAN` / `SLOP DETECTED` / `UNVERIFIED`; `APPROVED` / `REJECTED`; or `INIT` / `RUN` / `MAINTAIN` status), treating any `UNVERIFIED` item as a gate blocker.
2. **Pre-Ship Parity & Evidence:** Verbatim command summaries, exit codes, cache-isolation and VCS hygiene results, and surviving artifact paths.
3. **Findings & Blockers:** Structured defects or slop items (`path:line` or `probe_id`, root cause or why it lies, reproduction evidence, and required fix) plus any `unverified_risk_zone`.
4. **Next Action:** Either confirm release readiness or state the exact remediation and fresh re-verification required before approval.
