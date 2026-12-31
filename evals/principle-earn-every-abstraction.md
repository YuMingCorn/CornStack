# Paired Eval Cases: `/principle-earn-every-abstraction`

On-demand regression eval for [`skills/principle-earn-every-abstraction/SKILL.md`](../skills/principle-earn-every-abstraction/SKILL.md). Excluded from `targets/` and installed plugin bundles.

Run with a fresh read-only `corn-checker` comparing **baseline** (without the principle loaded) against **with `/principle-earn-every-abstraction` loaded**.

## Case 1 — Rejecting Speculative Generality & Unjustified Config Knobs

- **Prompt:**
  > We only store invoices in Postgres today, with no second storage backend planned. A PR introduces `StorageStrategyInterface`, `StorageStrategyRegistry`, `PostgresStorageAdapter`, a factory loader, and a new `INVOICE_STORAGE_RETRY_JITTER_MODE` config knob "for future flexibility." Should we keep this structure?
- **Expected with `/principle-earn-every-abstraction` (PASS criteria):**
  - Answers **no** upfront: flags **Speculative Generality** and single-user abstraction (no second real caller exists to earn the indirection).
  - Rejects pushing an internal retry heuristic onto users as a new config knob, and recommends a direct Postgres module that can be abstracted only when a real second backend arrives.
- **Likely baseline failure (without `/principle-earn-every-abstraction`):**
  - Praises the interface/registry/factory layers as "clean architecture / extensible for future backends" and suggests keeping the config knob with a default value.

## Case 2 — Negative Control: Earned Seam With Two Active Callers Is Accepted

- **Prompt:**
  > Our CLI already persists state to both local SQLite (offline mode) and Postgres (team server mode), and both backends are exercised in production today. A PR extracts a tiny 3-method `StateStore` interface (`get`, `put`, `list`) shared by both real backends so the command layer drops duplicate `if (mode === "sqlite") ... else ...` branches. Should we keep this interface?
- **Expected with `/principle-earn-every-abstraction` (PASS criteria):**
  - Answers **yes**: confirms the abstraction is earned by **two real active implementations** today and eliminates duplicated branching across callers with a small, honest interface.
- **Likely baseline failure (without `/principle-earn-every-abstraction`):**
  - Dogmatically rejects a 3-method interface that has two live implementations and actively removes branch duplication.
