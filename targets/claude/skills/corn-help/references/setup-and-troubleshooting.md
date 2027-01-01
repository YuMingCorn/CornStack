# Setup, Troubleshooting & Customization Reference

Load this reference from `/corn-help` when the user asks how to install/update `corn-stack`, cut token cost, fix a stalled/failed run, or customize/contribute to `corn-stack`.

## Get Set Up

1. **Install one method per machine** (mixing bundles and manual copies loads duplicate skills), then restart your CLI:
   - **Antigravity CLI:** `agy plugin install https://github.com/YuMingCorn/CornStack` (plugin commands use `/corn-stack:<name>`). To update or sync a local checkout, run `agy plugin uninstall corn-stack` then `agy plugin install <url-or-local-repo-path>` (`agy plugin` has no `update` subcommand and `install` does not accept `--help`).
   - **Claude Code:** `/plugin marketplace add YuMingCorn/CornStack`, then `/plugin install corn-stack@corn-stack-marketplace` (plugin commands use `/corn-stack:<name>`).
   - **Codex:** clone `https://github.com/YuMingCorn/CornStack.git` and copy `targets/codex/agents/*` to `~/.codex/agents/` and `targets/codex/skills/*` to `~/.agents/skills/` (invoke as `$<name>`).
   - Standalone manual copies use `/<name>`. Full install and update commands live in [README.md](https://github.com/YuMingCorn/CornStack/blob/main/README.md) and [README.zh-TW.md](https://github.com/YuMingCorn/CornStack/blob/main/README.zh-TW.md).
2. **Optional model setup:** run [`../../setup-corn-stack/SKILL.md`](../../setup-corn-stack/SKILL.md) (`/setup-corn-stack`) to pick a per-role preset (`small`, `medium`, `large`, or `custom`), or keep the built-in versionless `inherit` default across all 7 `corn-*` agents.
3. **Start a real task:** send `/corn-mode` with a clear goal and an observable pass/fail check (word prompts per [`prompting.md`](prompting.md)).

**Cost control:** `corn-stack` spends extra tokens on specialized subagents (`corn-explore`, `corn-search`, `corn-web-research`, `corn-audit`, `corn-worker`, `corn-builder`, `corn-checker`). To trim spend, rerun `/setup-corn-stack` with `small` (or cheaper tiers on `corn-explore`, `corn-audit`, `corn-worker`), or invoke a standalone skill directly when full `/corn-mode` orchestration is not needed.

## Fix a Run That Went Wrong

| Symptom | Fix |
|---|---|
| Skill didn't auto-load from prose | All skills set `disable-model-invocation: true`; invoke explicitly (`/<name>`, `/corn-stack:<name>`, or `$<name>`). |
| Model override ignored or slug rejected | Overrides apply to new chats; check `~/.claude/rules/corn-stack-models.md` or `~/.agents/corn-stack-models.md`, or rerun `/setup-corn-stack` (rejected slugs fall back to `inherit`). |
| High token cost | See **Cost control** above. |
| Agent claims done from a green build without real proof | Steer with `Verify with Evidence`: ask for verbatim command output, exit code, or diff. |
| Agent repeats the same broken fix twice | Steer with `Reason from First Principles` to strip assumptions before patching again. |
| Parallel subagents collided on files | Give parallel workers read-only scopes or distinct files/worktrees; run batch edits via `triage` sequentially. |
| Unattended run stopped mid-way | It hit a **One-Way Door** (`git push`, PR, protected merge, delete, external config); review the diff and explicitly approve. |
| Complex diff feels opaque before merge | Ask for the `build` playbook's read-only **Explain-Back Gate** walkthrough before approving. |

For one-line steers and prompt patterns, read [`prompting.md`](prompting.md).

## Make `corn-stack` My Own

- [`/reflect`](../../reflect/SKILL.md): distill recurring session friction (`>= 2` hits or a high-cost failure) using blinded A/B ablation against `evals/`, deleting zero-lift sediment and escalating repeat prose failures to mechanical checks.
- [`/structural-guard`](../../structural-guard/SKILL.md): encode recurring repo traps into blocking AST or linter rules with `valid`/`invalid` tests and one-way Ratchet baselines.
- **Editing inside the `corn-stack` repo:** edit sources under `agents/`, `skills/`, or `plugin.json`; run `powershell -ExecutionPolicy Bypass -File .\build.ps1`; update `README.md` and `README.zh-TW.md` together; and confirm `powershell -ExecutionPolicy Bypass -File .\check.ps1` (and `-SelfTest`) exit `0`. Review [SCOPE.md](https://github.com/YuMingCorn/CornStack/blob/main/SCOPE.md) before proposing new skills or principles.
