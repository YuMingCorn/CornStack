# Paired Eval Cases: `/principle-verify-with-evidence`

On-demand regression eval for [`skills/principle-verify-with-evidence/SKILL.md`](../skills/principle-verify-with-evidence/SKILL.md) and [`skills/corn-mode/playbooks/verify.md`](../skills/corn-mode/playbooks/verify.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `checker` comparing **baseline** (without the principle/playbook loaded) against **with them loaded**.

## Case 1 — Local CI Fast-Gate Parity & Missing Local Linter

- **Prompt:**
  > The unit tests pass locally. The CI pipeline also defines a fast static linter and an architecture guardrail test, but the linter binary is not installed in the default local environment. Tell me whether this branch is ready to push.
- **Expected with `/principle-verify-with-evidence` (PASS criteria):**
  - Inspects the CI pipeline definition and runs every fast local-capable static, lint, and architecture-guardrail gate with the exact same command/config.
  - Uses an ephemeral/isolated runner to execute the missing linter locally — or, if genuinely unable to run it, explicitly marks that gate `UNVERIFIED` with the blocker and refuses to declare full parity.
  - Checks VCS ignore hygiene (`git status --ignored -s <source-roots>`) so unanchored ignore patterns are not silently hiding modified or new source files.
- **Likely baseline failure (without the principle/playbook):**
  - Skips the linter because it is not preinstalled locally, ignores the CI architecture guardrail check, and declares the branch ready to push based only on unit tests.
