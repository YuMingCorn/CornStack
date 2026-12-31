# Word the prompt

A prompt states the intent, constraints, and observable done check. `/corn-mode` and its playbooks supply the steps, so a few plain sentences beat a rigid spec.

## Put in

- **Goal:** what is broken, missing, or needs proof.
- **Observable done check:** a test, command, invariant, or user flow that clearly passes or fails (`"make it better"` is not a check).
- **Proof to show:** verbatim command output, exit code, diff, before/after benchmark, or rendered screenshot/video.
- **Known context:** exact `path:line`, repro steps, error log, or failing CI job so agents skip blind search.
- **Real constraints:** `"repro first"`, `"read-only—don't edit code"`, `"zero behavior change"`, or `"stop before committing"`.

## Leave out

- **The how:** state the target outcome and let the playbook pick the cleanest implementation path.
- **Hand-written skill chains:** listing `/lexicon -> /arch-audit -> /verify` up front drops or reorders steps the playbook maintains; name a skill only to override one step.
- **Unverified cause theories:** let `corn-search` trace to the first broken state before anchoring on a guess.

## Load context first

- Unfamiliar domain, novice ask, learning goal, or rough draft prompt -> start with `/lexicon <request, draft prompt, topic, or path>` to lock practitioner terms, phrasing, and framing before acting or studying.
- Learning how a system fits together -> use `/drill-with-docs <question or path>` to trace point-to-line-to-plane into a living concept doc.
- Unfamiliar or tangled module -> run `/arch-audit <path>` (read-only through Phase 3) before proposing a refactor.
- Resuming in a fresh chat -> ask `/corn-mode resume this branch` (`handoff` playbook) to ground progress in live `git` and CI state rather than memory.

## Follow up short

- Once the chat holds the task, `"continue"` or `"fix the remaining blocker and re-verify"` is enough.
- Say `"new task"` when switching topics so `/corn-mode` matches a fresh playbook cleanly.

## Unattended runs

- `/corn-mode` executes reversible local **Two-Way Doors** directly (reads, local tests, scoped local edits, local branch creation).
- It pauses at **One-Way Doors** (`git push`, any PR including draft PRs, protected merges, destructive deletes, external writes/configs) with a deterministic diff and rollback path.
- Give exact local check commands, scope bounds (for example, `"use a fresh local branch"`), and a clear exit condition (`"if blocked after two root-cause attempts, stop and report the exact blocker"`).

## Steer in one line

- **Restate the goal:** `"I asked for a failing repro first, not a code fix yet."`
- **Name a `corn-stack` principle:**
  - `"Apply Verify with Evidence — show verbatim command output and exit code, not the build log."`
  - `"Apply Reason from First Principles — two fixes failed, strip assumptions before patching again."`
  - `"Apply Test Behavior, Not Mocks — replace the mocked SUT assertion with a Two-Edit Bar test."`
  - `"Apply Measure Before Changing — capture the baseline numbers before optimizing."`
  - `"Apply Fresh Independent Review — dispatch a fresh corn-checker to verify the fix."`
