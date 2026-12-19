---
name: principle-ground-in-source-truth
description: "Core accuracy principle: anchor every claim, symbol, diagram, and domain term in primary source code, configs, or official docs rather than memory. Use only when the user types /principle-ground-in-source-truth."
disable-model-invocation: true
---

# Ground in Source Truth

## The Principle

Anchor every claim, diagram, API call, and domain term in primary sources—actual source code, schemas, config files, git history, or official documentation—never in memory, filenames, or second-hand summaries.

## Why It Matters

Plausible symbol names, stale READMEs, and recalled CLI flags cause silent hallucinations, broken integrations, and misleading architecture diagrams.

## How to Apply

1. Read the actual implementation, type definition, config, or official spec before citing a symbol, flag, version, or behavior.
2. Attach a concrete anchor (`path:line`, command output, or primary URL) to each factual claim and label inferences explicitly.
3. When code and prose disagree, treat executable code and active config as ground truth and report the documentation drift.
4. When a primary source cannot be inspected or verified, state the exact gap instead of filling it from guesswork.

## Red Flags

- Guessing library options, CLI flags, or file paths from memory.
- Treating a grep hit or filename as proof of what the implementation does.
- Writing architecture diagrams or glossaries without reading the underlying modules.
- Presenting inferred behavior as observed fact.
