---
name: principle-test-behavior-not-mocks
description: "Core testing principle: test observable behavior through public boundaries and enforce the Two-Edit Bar instead of testing mock choreography. Use only when the user types /principle-test-behavior-not-mocks."
disable-model-invocation: true
---

# Test Behavior, Not Mocks

## The Principle

Tests must assert observable behavior through real public boundaries—not mock choreography or private implementation details. Every test must clear the Two-Edit Bar: turn red when observable behavior breaks, and stay green when internals are refactored.

## Why It Matters

Mock-heavy tests and call-spy assertions produce "false green" suites that break on harmless refactors while letting real integration, serialization, validation, and state bugs ship undetected.

## How to Apply

1. Drive the real System Under Test (SUT) through its public API, CLI, or endpoint with real collaborators or lightweight in-memory fakes.
2. Mock only true external boundaries (network services, system clock, payment/email gateways)—never the SUT or its internal helpers.
3. Assert return values, state transitions, persisted records, and error contracts rather than `toHaveBeenCalledWith` spy sequences.
4. Check every test against the Two-Edit Bar: confirm a real behavior mutation fails it and an internal rename preserves it.

## Red Flags

- Mocking the module under test, patching private methods, or asserting exact internal call counts.
- Tautological assertions (`expect(mockOut).toBe(mockOut)` or asserting only that a mock was called).
- Swallowed exceptions (`try { ... } catch {}` or `|| true`) and silent test skips.
- Needing to rewrite assertions after an internal refactor that kept external behavior identical.
