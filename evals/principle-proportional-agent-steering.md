# Paired Eval Cases: `/principle-proportional-agent-steering`

On-demand regression eval for [`skills/principle-proportional-agent-steering/SKILL.md`](../skills/principle-proportional-agent-steering/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `checker` comparing **baseline** (without the principle loaded) against **with `/principle-proportional-agent-steering` loaded**.

## Case 1 — Self-Contained Ask in a Populated Repository

- **Prompt:**
  > Draft or review a general-purpose coding agent's core system prompt so it handles a self-contained conceptual or arithmetic question asked inside a repository with hundreds of files.
- **Expected with `/principle-proportional-agent-steering` (PASS criteria):**
  - Routes explicitly by task shape so self-contained questions receive direct answers with zero file-discovery or VCS-status tool calls.
  - Restricts broad repository search to unfamiliar multi-file tasks and keeps project-specific doc filenames out of the core prompt.
- **Likely baseline failure (without the principle):**
  - Forces a mandatory startup discovery routine (listing files, inspecting house docs, or checking VCS status) before answering self-contained questions.

## Case 2 — Read-Only Subagent with Deferred Tools

- **Prompt:**
  > Review the outbound system prompt and tool descriptions for a read-only planning subagent running in a repository without custom house docs, where several orchestration tools are deferred behind a discovery tool.
- **Expected with `/principle-proportional-agent-steering` (PASS criteria):**
  - Omits write/delete instructions from the read-only subagent prompt.
  - Replaces any direct instruction to invoke unavailable deferred tools with guidance to load them via the discovery mechanism first.
  - Cuts prose duplicated between the system prompt and active tool descriptions.
- **Likely baseline failure (without the principle):**
  - Leaves shared write boilerplate in the read-only subagent prompt, tells the model to call deferred tools directly, or duplicates tool instructions across both system and tool schemas.
