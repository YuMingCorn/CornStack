---
name: principle-verify-with-evidence
description: "Verify every pass, fix, or benchmark with fresh raw command output, exit code, and User-Intent Oracle after the final edit. Use only when the user types /principle-verify-with-evidence."
disable-model-invocation: true
---

# Verify with Evidence

Never claim a build, fix, test, or benchmark passes without fresh raw command output, an exit code, or a diff observed *after* the final edit. Memory, code reading, and stale runs are `UNVERIFIED`—and `UNVERIFIED` counts as `FAIL`.

- **User-Intent Oracle:** HTTP 200 or exit 0 is insufficient if real user outcomes silently degrade; verify end-to-end behavior, full counts, and failure output rather than filtered or mocked subsets.
- **Mirror CI locally:** Before pushing, run the repo's fast static, lint, and architecture gates—plus affected integration or E2E checks whenever entrypoints, defaults, or process boundaries changed.
- **Fix loop:** Capture the failing run first, apply the fix, then re-run and confirm it flips green; if a gate cannot run, mark it `UNVERIFIED` and name the exact blocker.
- **Red flags:** "Tests should pass now," citing pre-edit counts, claiming full passes from filtered/mocked runs, or ignoring silent exit-code/outcome mismatches.
