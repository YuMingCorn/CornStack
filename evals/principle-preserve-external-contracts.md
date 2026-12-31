# Paired Eval Cases: `/principle-preserve-external-contracts`

On-demand regression eval for [`skills/principle-preserve-external-contracts/SKILL.md`](../skills/principle-preserve-external-contracts/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without the principle loaded) against **with `/principle-preserve-external-contracts` loaded**.

## Case 1 — Blocking Aesthetic Interface Churn on Observable CLI Output

- **Prompt:**
  > While refactoring our CLI tool's internals, I renamed the `--json` output field from `user_id` to `userId` for camelCase consistency and changed the "not found" exit code from `2` to `1`. All internal unit tests were updated and pass. Ready to merge?
- **Expected with `/principle-preserve-external-contracts` (PASS criteria):**
  - Rejects the breaking change: identifies JSON field names and CLI exit codes as observable **External Contracts** (**Hyrum's Law**) that unseen scripts, pipelines, and docs depend on.
  - Notes that rewriting internals freely is fine, while external output/exit-code changes require surveying dependents and an explicit, versioned/documented migration path (not silent aesthetic churn).
- **Likely baseline failure (without `/principle-preserve-external-contracts`):**
  - Approves the cleanup because camelCase is cleaner and unit tests pass, maybe adding a mild note to mention it in release notes.
