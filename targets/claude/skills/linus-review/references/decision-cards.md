# Review Decision Cards (Fast Trade-Off Verdicts)

Load this reference when a finding involves a design trade-off or borderline verdict during `/linus-review`. Apply the matching card before writing long prose, and always check the **When it does NOT apply** boundary to avoid dogmatic false positives.

---

### Card 1: The Regression (External Contract Break)
- **If:** A change breaks previously working behavior, documented semantics, or an observable **External Contract**.
- **Then:** `REJECT` immediately, regardless of how clean the new design is.
- **Why:** Breaking existing users destroys earned trust; internals can always be rewritten later.
- **When it does NOT apply:** Fixing a verified security vulnerability, or an explicitly coordinated, documented breaking migration where dependents are updated.

### Card 2: The Special Case
- **If:** A branch, state flag, or parameter exists only to patch around one awkward input, boundary item, or caller.
- **Then:** `REQUEST CHANGES` (or `REJECT` if it fractures core architecture). Reshape the data representation or boundary until the special case vanishes into the normal path.
- **Why:** Managing a special case is a bandage; eliminating it is **Design Taste**—removed branches cannot harbor bugs.
- **When it does NOT apply:** Genuine irreducible domain distinctions with truly different invariants (for example, an explicit bootstrap phase or hardware/protocol asymmetry).

### Card 3: The Hypothetical User (Speculative Generality)
- **If:** Abstractions, hooks, plugins, or generic interfaces exist "for future flexibility" with only one real caller today.
- **Then:** `REQUEST CHANGES` — demand the concrete second caller or delete the layer.
- **Why:** Speculative generality collects maintenance tax today for a future that rarely arrives in the guessed shape.
- **When it does NOT apply:** Explicit public extension points defined by an approved product/platform specification with immediate external consumers.

### Card 4: The Parallel Path
- **If:** A new interface or helper duplicates an existing tested mechanism with slightly different semantics.
- **Then:** `REQUEST CHANGES` — extend or fix the existing path instead.
- **Why:** Two paths for one job double testing, bug surface, and future drift.
- **When it does NOT apply:** Controlled strangler migration of an **External Contract** with an explicit deprecation plan and removal boundary.

### Card 5: The Cleverness Tax
- **If:** A dense, tricky, or precedence-ambiguous construct replaces a plain, boring version.
- **Then:** `REQUEST CHANGES` (or `REJECT` if operator precedence risks silent wrong answers) — require the obvious version.
- **Why:** Clever code optimizes for the author's moment of writing at the expense of every tired future reader.
- **When it does NOT apply:** Measured hot-path optimizations with clear comments/tests where the complexity demonstrably buys required performance or algorithmic order gains.

### Card 6: The Unmeasured Claim
- **If:** "Faster," "lower overhead," or "more efficient" is claimed without controlled before/after numbers on identical configs.
- **Then:** `REQUEST CHANGES` — require measurements before debating the optimization.
- **Why:** Performance intuition is frequently wrong; correctness and clarity outrank unverified speedups.
- **When it does NOT apply:** Provable algorithmic complexity improvements (such as `O(n^2)` to `O(n log n)`) or obvious elimination of redundant I/O where correctness is preserved.

### Card 7: Security vs. Usability
- **If:** A shortcut weakens a real trust, auth, or boundary check for minor convenience.
- **Then:** `REJECT` — security defects are correctness bugs and are fixed at the boundary.
- **Why:** A convenient system with an exploitable boundary is broken.
- **When it does NOT apply:** Purely theoretical threat models whose mitigation breaks real usability or adds severe complexity for negligible real-world risk.

### Card 8: Bisectability & The Honest Small Fix
- **If (mixed diff):** A bug fix bundles unrelated refactors, renames, or cleanups -> `REQUEST CHANGES` to split into atomic, bisectable commits.
- **If (honest small fix):** A tiny, focused patch fixes a real bug cleanly inside an ugly existing subsystem -> `APPROVE` the fix and note the surrounding design smell separately as non-blocking follow-up.
- **Why:** Never block real user relief by demanding a subsystem rewrite, and never bury a regression inside a mixed refactor.

### Card 9: The Boundary Call
- **If:** A change stays entirely inside one module's private internals without violating global invariants or crossing **External Contracts**.
- **Then:** Defer on local aesthetic taste; focus scrutiny on boundaries, invariants, and caller contracts.
- **Why:** Fighting over module interiors wastes review bandwidth; boundaries are permanent, interiors are cheap to rewrite.

---

## Card Conflict Precedence

When two cards pull in opposite directions:
1. **Correctness, Safety & Real Security Boundaries** win first (preventing silent corruption and fixing verified security vulnerabilities outrank convenience and legacy compatibility).
2. **Regression / External Contract** wins next (never break working callers for features, cleanup, or speedups).
3. **Measured Performance & Provable Algorithmic Gains** follow correctness and contracts.
4. **Special-Case Elimination, Complexity Budget & Bisectability** outrank convenience and local style.
5. **Cosmetic Style** never blocks a merge on its own.
