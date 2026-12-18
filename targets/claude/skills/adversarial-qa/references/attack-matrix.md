# Adversarial Attack Matrix

Execute all 6 attack classes against every target surface. Design at least **2 distinct hostile probes per class** (minimum 12 probes per target). Drive the real artifact from outside its implementation boundary.

---

## The 6 Mandatory Attack Classes

### 1. Happy Path + Persistence Verification
Prove the normal flow actually persists and survives a cold restart, not just in-memory state.
- Run the core workflow end-to-end, exit the process cleanly, restart cold, and verify data, state, and exit status match expectations.
- Run the same workflow twice (idempotency check): verify no duplicate records, corrupted state, or broken locks.

### 2. Edge Cases (Boundary Extremes)
Feed values that break parsers, math, buffers, and path handling.
- Empty string `""`, whitespace-only `"   "`, `0`, `-1`, huge integers (`2**63`), NaN/Inf, ultra-long strings (64 KB+ single line).
- Hostile characters: quotes `' "`, shell metacharacters `` ; | & $() ` ``, path separators `\ / ..`, null bytes `\x00`, CRLF vs LF, RTL/Unicode/emoji/combining marks.
- Boundary limits: exact max length, max + 1, 0-byte file, deeply nested JSON/YAML (100+ levels).

### 3. Negative Testing (Malformed & Hostile Input)
Feed invalid formats and out-of-contract requests; verify clean structured errors without crashes or partial writes.
- Truncated JSON/TOML/YAML, wrong types (string where int expected, array where object expected), missing required fields, unknown extra keys.
- Out-of-order steps, double-submit / rapid-fire spam (20+ identical invocations in a tight loop), invalid CLI flag combinations.

### 4. State & Sequence Corruption (Concurrency & Interruption)
Attack ordering assumptions, shared state, and crashes mid-operation.
- **Multi-process race:** launch 2-5 real instances simultaneously writing to the same config, DB, lockfile, session, or cache directory.
- **Mid-flight interruption:** send `SIGINT`/`SIGTERM`/hard kill during I/O, network streaming, or state writes; restart and verify no half-written files or deadlocks.
- **External mutation mid-session:** modify, delete, or chmod read-only a state file while the process is running.

### 5. Permission, Isolation & Boundary Escape
Attempt to cross trust, filesystem, or authorization boundaries.
- Path traversal (`../../outside`, symlinks pointing outside workspace, Windows UNC / drive-letter jumps, case-collision filenames).
- Unauthenticated / wrong-role / wrong-tenant requests, prompt injection or untrusted plugin/config payloads trying to escalate privileges or execute arbitrary commands.
- Read-only directories, missing `$HOME`, unwritable temp dir, stale lockfiles owned by dead PIDs.

### 6. Error Recovery & Crash Resilience
Break dependencies and verify the software degrades cleanly and recovers once healthy.
- Unreachable backend (connection refused, DNS failure, HTTP 429/500/502, mid-stream TCP reset, malformed SSE/chunked body, slow drip timeout).
- Corrupted on-disk state (garbled UTF-8, truncated JSONL tail, zero-byte state file, wrong schema version) -> verify clean recovery or actionable error with zero hang and zero data loss of untouched files.

---

## Domain-Specific Probe Extensions

Add the matching domain probes on top of the 6 classes:

| Target Surface | Mandatory Real-Boundary Driver | High-Yield Breakpoints |
| --- | --- | --- |
| **CLI / TUI** | Real subprocess + PTY (`ConPTY` / `pty`) | Resize storms, fast keybursts, non-UTF8 stdin, piped stdout (`isatty=False`), `Ctrl+C` during streaming, multi-instance startup |
| **HTTP / API / RPC** | Real bound server + real HTTP client | Oversized body, wrong `Content-Type`, slowloris/client disconnect mid-response, duplicate idempotency keys, race on PATCH/DELETE |
| **Files / Config / DB** | Real temp workspace on disk | Atomic write crash, trailing garbage, symlink escape, concurrent reader/writer, Windows file-lock contention |
| **AI Agent / Plugins / Tools** | Real local or sandbox endpoint + real filesystem | Tool-call infinite loops, prompt injection in file contents, malformed tool JSON args, partial stream abort, untrusted plugin manifest |

---

## 0-Bug Penalty Rule (Hell-Mode Round 2)

If all Round 1 probes pass with zero failures:
1. Select the **3 highest-risk failure surfaces** in the target.
2. Combine at least **two failure modes per probe** (examples: concurrent writer + mid-write kill + immediate cold restart; symlink + path traversal + unicode normalization; slow malformed stream + `Ctrl+C` + retry in same session).
3. Capture raw proof for every Hell-Mode probe. If it still survives, state specifically which invariant held and what evidence proved it.
