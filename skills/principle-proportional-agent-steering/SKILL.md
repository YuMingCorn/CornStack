---
name: principle-proportional-agent-steering
description: "Core prompt-engineering principle: scale agent instructions to task shape, keep project-specific paths out of core prompts, reference deferred tools only through discovery, and cut cross-surface prefix duplication. Use only when the user types /principle-proportional-agent-steering."
disable-model-invocation: true
---

# Proportional Agent Steering

## The Principle

Write agent instructions that scale effort to what the user asked instead of forcing one fixed multi-step script on every turn.

## Why It Matters

One-size-fits-all system prompts trigger reflexive tool loops on self-contained questions, leak repo-specific paths into general-purpose harnesses, instruct models to call hidden tools that fail at runtime, and multiply wasted prefix tokens across every turn of a session.

## How to Apply

1. **Route by task shape first.** State explicitly that self-contained questions require direct answers with zero workspace discovery, known single-file edits require scoped inspect-edit-verify, and broad repository search applies only to unfamiliar multi-file tasks.
2. **Keep project conventions out of the core prompt.** Keep specific repository filenames and house documentation paths out of general-purpose system prompts; deliver project-local conventions at the workspace boundary.
3. **Reference deferred tools only through discovery.** Direct the model to hidden or deferred tools exclusively via the active tool-discovery mechanism so prompts stay consistent with the live tool schema.
4. **Align every surface.** Audit subagent prompts, read-only modes, and tool descriptions so none contradict the lead prompt or inject write instructions into read-only roles.
5. **Price every sentence across turns.** Cut prose duplicated between the system prompt and tool descriptions; every redundant token in the active prefix is paid on every turn.

## Red Flags

- A general-purpose system prompt opening with a mandatory multi-step file-discovery script for every user turn.
- Hardcoded repository filenames or house doc paths baked into a reusable agent prompt.
- A planner or read-only subagent instructed to call a deferred tool directly without naming the discovery mechanism, or carrying write/delete guidance.
- Identical usage instructions repeated in both the system prompt and individual tool descriptions.
