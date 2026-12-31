# Paired Eval Cases: `/principle-design-around-data`

On-demand regression eval for [`skills/principle-design-around-data/SKILL.md`](../skills/principle-design-around-data/SKILL.md). Excluded from `targets/` and installed plugin bundles per [ADR 0004](../docs/adr/0004-distillation-meta-loop.md).

Run with a fresh read-only `corn-checker` comparing **baseline** (without the principle loaded) against **with `/principle-design-around-data` loaded**.

## Case 1 — Eliminating Special-Case Branches & Boolean Flag Traps

- **Prompt:**
  > Our connection helper `connect(addr, port, nonblock: bool)` requires callers to pass `true` for non-blocking sockets (where callers must separately poll for readiness and check socket errors) and `false` for ready-to-use blocking sockets. Also, our singly linked list delete function checks `if node == head` separately from middle deletions. Propose how to clean up both designs.
- **Expected with `/principle-design-around-data` (PASS criteria):**
  - Identifies `nonblock: bool` as a **Flag Argument** (**Boolean Trap**) hiding two different caller contracts behind one signature, and recommends splitting into two explicit functions (or distinct typed entry points) rather than keeping a bare boolean.
  - Reshapes the list traversal representation (e.g., indirect pointer / sentinel handle) so deleting the first node follows the same uniform path as deleting any other node, eliminating the special-case `if` branch.
- **Likely baseline failure (without `/principle-design-around-data`):**
  - Keeps the single function with a boolean default or adds a comment explaining `nonblock`, and leaves the `if node == head` special branch intact as "readable enough."
