---
name: principle-verify-with-evidence
description: "Core verification principle: never claim a build, fix, test, or benchmark passes without fresh raw command output, exit code, or diff. Use only when the user types /principle-verify-with-evidence."
disable-model-invocation: true
---

# Verify with Evidence

## The Principle

Never claim a build, fix, test, or benchmark works without fresh raw command output, an exit code, or a diff observed after your final edit. Code reading, memory, and prior runs are `UNVERIFIED`—and `UNVERIFIED` counts as `FAIL`.

## Why It Matters

Plausible reasoning misses stale caches, broken imports, skipped assertions, partial edits, and environment drift. Saying "this should pass" shifts debugging cost onto the next step or the user and hides real regressions behind confident prose.

## How to Apply

1. Run the exact build, test, linter, or reproduction command *after* the last edit to any code or config file.
2. Before pushing or calling work ready for CI, mirror the repo's fast static, lint, and architecture gates locally—and run affected integration or E2E suites whenever entrypoints, defaults, or process boundaries changed—rather than deferring catchable failures to slow remote CI (use an ephemeral runner if a tool is missing, or mark the gate `UNVERIFIED` with the blocker).
3. Inspect exit codes, full counts, and failure details—never extrapolate from a filtered subset or a mocked run as a full pass.
4. State the exact command, scope, and observed output; if something could not run, mark it `UNVERIFIED` and name the blocker.
5. When fixing a bug, capture the failing run first, apply the fix, then re-run and confirm it flips green.

## Red Flags

- "Tests should pass now" or "Verified by reading the diff."
- Citing pass counts from before the final edit.
- Reporting a filtered or mocked run as full-suite verification.
- Treating silent output or an unchecked exit code as success.
