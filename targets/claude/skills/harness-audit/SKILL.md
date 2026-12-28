---
name: harness-audit
description: "Audit an LLM agent harness across inference KV-cache stability, cold-prefix token economics, prompt/subagent steering coherence, and benchmark grader fidelity. Read-only diagnosis by default. Use only when the user types /harness-audit."
argument-hint: "[optional codebase path, trace log, or benchmark results]"
disable-model-invocation: true
---

# Harness Audit

Run this audit whenever an agent shows unexplained token cost, latency overhead, reflexive tool loops, or suspicious benchmark scores. Static architecture audits verify module structure; this audit-book verifies behavior at the boundary between the codebase, inference engines, language models, and evaluation graders.

Read-only by default through Phase 4. Propose prioritized fixes and edit files only after explicit user approval.

## Scope Boundary vs. Static Architecture Audit

- **Static architecture audit** checks code structure (acyclic dependency graph, module coupling, type safety, complexity, startup imports).
- **Harness audit** checks model-facing and engine-facing behavior invisible to static AST checks (prefix-cache physics, active tool-schema token cost, prompt-induced turn inflation, subagent/tool contradictions, and benchmark grader fidelity against real datasets).

## Phase 1: Prefix & KV-Cache Physics

1. Capture two real Turn-1 outbound model requests from two distinct workspaces (one version-controlled, one plain directory; and with empty vs. populated memory/context stores).
2. Diff the serialized `system` message and active `tools` array byte-for-byte.
3. Flag any volatile string (workspace path, temporary directory, timestamp, hash-mismatch notice, session ID, random token) inside the static `system` prefix.
4. On live benchmark or trace logs, separate Turn-1 `cached_tokens` from overall multi-turn KV hit rate. Report Turn-1 KV hit rate explicitly so multi-turn reuse never masks a 0% cross-task prefix cache miss.
5. Verify volatile workspace and runtime state is delivered exclusively via a late-bound user reminder turn.

## Phase 2: Cold-Prefix Token Economics

1. Measure exact character and estimated token counts for every system block, always-loaded context file (e.g., workspace/user instruction files and always-on rules), and active tool schema sent on Turn 1.
2. Compute total cold Turn-1 prefix: `tokens(system_message) + tokens(context_files) + tokens(active_tool_schemas)`.
3. Rank active tool schemas and always-loaded context-file blocks by size and flag:
   - Prose duplicated across the system prompt, context files, and tool descriptions.
   - Internal constant names or implementation details leaked into tool descriptions.
   - Heavy orchestration, scheduling, or background tools loaded eagerly in single-shot or headless modes instead of deferred on demand.
   - Write/mutation instructions injected into read-only modes or read-only subagents.
   - High-token context-file rules that carry fixed per-turn tax without an observable failure mode or paired eval proving lift (candidates for A/B context-file ablation).
4. Multiply the cold prefix by median turns per task to quantify true session token cost.

## Phase 3: Built-In Prompt & Subagent Inventory

1. Enumerate every built-in prompt string across lead agents, subagents, compaction/summarization, memory recall/extraction, classifiers, loop guards, and built-in commands.
2. Audit every entry against six failure modes:
   - `[F1]` Dynamic prefix leaks inside `system` messages.
   - `[F2]` Hardcoded multi-step discovery or repository-specific filenames forced onto unrelated prompts.
   - `[F3]` Contradictions with proportional steering or direct references to deferred/unavailable tools without naming the discovery mechanism.
   - `[F4]` Redundant boilerplate or write instructions injected into read-only modes.
   - `[F5]` Hardcoded locale/language strings colliding with foreign-language or strict-format prompts.
   - `[F6]` Missing convergence, turn-budget, or circuit-breaker guidance on long loops.

## Phase 4: Benchmark & Grader Fidelity

1. Before trusting any benchmark pass rate, inspect error counts, timeouts, uncached prompt tokens, Turn-1 KV hit rate, and tool error samples per axis.
2. Trace every 0% or anomalous axis to verbatim grader failure reasons.
3. Sweep graders and verifiers offline across all real cached dataset rows (not synthetic hand-written fixtures) to catch key-format mismatches, delimiter splitting bugs, missing comparison helper imports, and semantic drift.
4. Inspect **eval-lift and ablation anomalies** when context files or rule blocks are loaded:
   - Flag rules that add measurable Turn-1 prefix tokens while showing zero or negative pass-rate delta across paired/ablated eval runs (sediment candidates).
   - Flag recurring error classes that persist even when an explicit prose rule is active in context (escalation candidates for deterministic hooks, linters, or harness guards rather than more prose).
5. Verify the benchmark runner supports:
   - Fail-closed baseline reuse across identical `(model, sampling_params, timeout, network_policy)` configurations.
   - Deliverable snapshotting for zero-GPU offline regrading after grader fixes.
   - Always-on visibility of uncached tokens, Turn-1 KV hit %, and compact tool-error samples even when raw logs are excluded.

## Deterministic Guardrails to Encode (Optional Phase 5 After Approval)

1. **Cross-workspace prefix byte-identity test:** assert byte-identical `system` and `tools` across two distinct workspaces (VCS vs. non-VCS).
2. **Total cold-prefix token ceiling test:** enforce an upper token budget on `system + active_tools` combined.
3. **Real-dataset grader smoke sweep:** verify zero unhandled keys, delimiters, or imports across all cached benchmark rows offline.

## Output Format

1. **Verdict & Headline Metrics:** cold Turn-1 `(system + tools)` size, cross-workspace prefix identity (`PASS`/`FAIL`), Turn-1 KV hit rate (if logs provided), and top cost multiplier.
2. **Prompt & Tool Inventory Table:** `Location | Symbol | Chars / ~Tokens | Failure Modes [F1..F6] | Severity (P0/P1/P2/OK)`.
3. **Prioritized Fix Plan:** P0/P1/P2 defects with measured impact, smallest clean fix, and exact verification target.
