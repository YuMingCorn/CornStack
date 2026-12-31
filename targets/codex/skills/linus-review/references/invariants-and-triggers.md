# Invariants & Review Triggers (Language-Agnostic Reference)

Load this reference when inspecting implementation diffs or source files during `/linus-review`. This catalog is a starting lens, not a ceiling—verify cross-file contracts and keep asking what else can fail silently.

## Blast-Radius Safety Evidence Ladder (Cross-File Claims)

When verifying whether a change breaks callers, invariants, or security boundaries across files, tag load-bearing safety claims with their highest achieved proof level:

- **L1 (Runtime-verified):** Proven by a real executed test, probe, or reproducer with raw output.
- **L2 (Compiler / type-system proof):** Exhaustively guaranteed by the compiler, type checker, or schema validator across all call sites.
- **L3 (Exhaustive static caller audit):** Every caller/consumer located via full repo search (`rg`/`grep`) and inspected at `path:line`.
- **L4 (Local code trace):** Traced along visible paths with dynamic/reflection/external callers unverified (state the blind spot).
- **L5 (Unverified hypothesis):** Assumption only—never assert "safe" or "no callers affected" at L5.

---

## Pass 1 — Non-Negotiable Global Invariants (`REJECT`)

### 1. External Contract Stability & Regressions
- **Silent public contract break:** Changing exported signatures, return semantics, error contracts, CLI flags, output/file formats, or defaults without auditing every dependent caller, doc, or parser (**Hyrum's Law**).
- **Documented behavior violation:** Diverging from written specifications, help text, or declared interfaces.
- **Regression on working setups:** Breaking previously working behavior—even in obscure configurations—without a verified security imperative or coordinated migration path.
- **Cross-file contract mismatch:** Header/type declaration, implementation, and callers disagreeing on ownership, nullability, allocation, or state-machine transitions.

### 2. Crash Discipline vs. Explicit Error Propagation
Keep these two invariants distinct—both are mandatory:
- **No fatal abort on recoverable or external input (Crash Discipline):** Never use fatal assertions (`panic`, `abort`, `BUG_ON`, `exit`) or OOM-abort paths for malformed external input, transient I/O faults, caller errors, or resource exhaustion where returning an error lets the caller degrade or recover. Reserve fail-fast aborts strictly for truly unrecoverable internal memory/state corruption.
- **No silent error swallowing (Explicit Error Propagation):** Never discard checked return values, ignore partial reads/writes, swallow exceptions (`catch {}`), or silently default away failures on load-bearing operations. An error hidden at the source becomes silent data corruption downstream.
- **Reliable failure handlers:** Error-recovery and diagnostic paths must not assume intact state (valid memory, unlocked mutexes, intact stack/terminal state) or fail in ways that mask or compound the original fault. Cleanup wired only to normal exit paths while ignoring signal/error exits violates this invariant.

### 3. Lifetime & Resource Ownership
- **Escaping local references:** Passing, caching, registering, or returning a reference/pointer to a frame-local object that can outlive the call frame (including early exits on cancellation or error signals).
- **Premature release of live anchors:** Freeing or closing a resource still referenced as a sentinel, tail, handle, or lookup anchor.
- **Ambiguous ownership tests:** Deciding whether to free via compound heuristics (e.g., `refcount == 0 || list_empty()`) or racy `if count > 1` checks instead of one authoritative ownership transfer or designated release callback—invites double-free or use-after-free.
- **Unbounded or unowned shared state:** Sharing mutable resources across threads/tasks without explicit ownership or lifetime rules, or allowing unbounded allocations driven directly by untrusted input size.

### 4. Concurrency & Ordering Correctness
- **Data race (unsynchronized shared memory):** Concurrent access to the same mutable state where at least one access writes, without explicit synchronization or memory-ordering primitives (acquire/release, locks, channels). Never rely on compiler or CPU execution order.
- **Race condition across locked steps:** Protecting individual reads/writes while leaving a multi-step check-then-act invariant unlocked so interleaved ordering corrupts state.
- **Lock-upgrade deadlock:** Upgrading a shared read lock to an exclusive write lock without releasing first—two concurrent upgraders wait on each other forever (Hold-and-Wait + Circular Wait).
- **Recursive non-reentrant lock or lock-order inversion:** Taking a non-reentrant lock along a path that re-enters it, or acquiring multiple locks in inconsistent order across call sites.
- **Pointless or mismatched lock:** Locking around code that never touches the contended state while mutating shared state outside the critical section.

### 5. Security Boundaries & Boundary Hardening
- **TOCTOU (CWE-367):** Checking authorization, permissions, or resource state at one time and operating on the resource later across a non-atomic window where state can change. Enforce checks atomically at entry or on the opened handle/descriptor.
- **Late security initialization:** Accepting untrusted input before credentials, randomness sources, clocks, or trust boundaries are initialized.
- **Exempted "special" paths:** Adding an alternate entry point, internal shortcut, or creation flow that bypasses validation or authorization checks enforced on sibling paths.
- **Replication of broken security shapes:** Wrapping a historically unsafe mechanism while inheriting its trust flaws.
- **Unvalidated boundary crossing:** Treating untrusted network, file, CLI, or IPC values (such as indices, lengths, descriptors, or buffer terminators) as valid without explicit bounds checking at the boundary.

### 6. Silent Operator-Precedence & Expression Traps
Silent mis-binding ships wrong values with no crash; rank it as a Pass 1 correctness bug:
- Mixing operators of non-obvious precedence (especially bitwise `& | ^` with comparison `== != <` or logical `&& ||`) without explicit parentheses.
- Embedding assignments inside conditions or function arguments where readers cannot tell whether the stored value or a comparison result is tested.
- Nesting or chaining conditional (ternary) expressions.
- Note: **Never flag redundant parentheses** that make grouping obvious—parentheses are free; ambiguity is expensive.

---

## Pass 2 — Structural & Tactical Smells (`REQUEST CHANGES` / `NITPICK`)

Suppress Pass 2 nitpicks whenever Pass 1 blocks.

### 7. Design Taste & Special-Case Elimination
- Branches guarding "the first element," "the empty state," or one distinguished caller that disappear once the data structure is chosen properly.
- Asymmetric treatment of one operation among symmetric siblings without a domain reason.
- Stacking another state flag or special branch onto existing workarounds instead of fixing the underlying model.
- **Impossible-State Bandage:** Adding defensive `if` checks for internal states that supposedly "cannot happen" instead of fixing the invariant at the producer. (Keep real **Boundary Hardening** at untrusted external boundaries; reject dead internal bandages.)

### 8. Complexity Budget, Reuse & API Honesty
- **Speculative Generality & single-user abstraction:** Exported helpers, generic hooks, or indirection layers introduced alongside only one caller ("show me the second user").
- **Parallel path:** New infrastructure duplicating an existing tested mechanism with slightly different semantics instead of extending or fixing the existing path.
- **Pushing decisions to configuration:** Adding user-facing knobs/tunables for choices the implementation should make cleanly.
- **Cleverness tax:** Dense, obscure constructs replacing obvious boring code without measurable payoff.
- **Flag Arguments (Boolean Traps):** Bare boolean parameters (`connect(addr, true)`) hiding two distinct behavioral contracts or caller obligations behind one function—split into named functions or a clear enum.
- **Dishonest return contracts:** Returning an echoed input instead of a distinct status, forcing callers to handle unactionable errors, or requiring out-of-band setup calls outside the normal usage flow.
- **Encapsulation leaks:** Passing private internal structs across module boundaries or making callers compute invariants the callee owns.

### 9. Verification, Performance & Change Hygiene
- **Missing test/reproducer proof:** Behavior changes without evidence of execution, or bug fixes with no concrete failure trace/reproducer.
- **Unmeasured performance claims:** Asserting speedups or overhead without apples-to-apples before/after measurements on identical configs including adverse cases; "optimizations" that disable useful work to mask a symptom; unprivileged callers triggering globally expensive operations.
- **Non-bisectable scope creep:** Mixing unrelated refactors, renames, or cleanups into a bug fix—one patch, one purpose.
- **Error-handling inconsistency (`REQUEST CHANGES`):** Sibling paths returning different error conventions or mixed zero-on-success vs. zero-on-failure rules inside one module; unbounded warning spam vs. silence on serious should-never-happen diagnostics (prefer bounded/once diagnostics).
- **Documentation & diagnostic drift (`REQUEST CHANGES`):** Commit messages explaining *what* without *why*, comments contradicting live code, error messages naming the wrong resource/condition, or colliding non-descriptive public names.
- **Cosmetic style & wording (`NITPICK` only — never blocks merge):** Naming taste, formatting preferences, comment phrasing, or minor stylistic polish when correctness and clarity already hold.
