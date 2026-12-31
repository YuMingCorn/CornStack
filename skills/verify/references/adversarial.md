# Zero-Trust Adversarial E2E Gate

Black-box verification against the real built artifact across its public boundary. Inherit every rule below across all waves and subagents.

## 1. Zero-Trust Constitution & Evidence Contract

1. **Guilty Until Proven Live:** Ignore prior test claims, comments, and PR prose. Drive the real built artifact with zero mocks, zero monkeypatches, and zero stubbed SUTs. Code reading alone is `UNVERIFIED`.
2. **Verbatim Evidence Only:** Attach exact executed command/action and unmodified stdout, stderr, exit code, wire trace, or state diff to every probe. Never paraphrase, extrapolate, or fabricate output.
3. **Zero Skips, Zero False Positives:** Execute all 6 attack classes (>= 2 probes per class, min 12 probes). Partial coverage, mocked SUTs, swallowed exceptions, or unreachable probes are `UNVERIFIED` (counted identically to `FAIL`).
4. **Verify Preconditions Explicitly:** Never assume clean environments, valid inputs, sequential callers, or healthy dependencies. State and verify preconditions live.
5. **Role Isolation:**
   - **Breaker (read-only):** Attacks public boundaries and writes MREs. Never edits production code or weakens probes.
   - **Builder (remediation only):** Implements root-cause fixes and zero-mock regression tests. Never approves its own fix; a **fresh Breaker** with zero shared context re-verifies.

Every live probe returns a canonical record:

```json
{
  "probe_id": "IA-01 | RB-02 | BD-01 | HM-01",
  "attack_class": "string",
  "executed_action": "exact reproducible command, request, or interaction",
  "raw_output": "unmodified stdout, stderr, exit code, or state diff",
  "probe_status": "PASS | FAIL | UNVERIFIED",
  "unverified_reason": "string | null (required when UNVERIFIED)"
}
```

## 2. E2E Gate State Machine

```text
[S0: INIT] -> [S1: E2E_BASELINE] -> [S2: ADVERSARIAL_WAVE]
                 │ (FAIL/UNVERIFIED)   │ (FAIL/UNVERIFIED)
                 └──▶ [B1: FORENSICS] ◀┘
                                       │
   ├──(failed > 0 OR unverified > 0)───┴──────────────────▶ [S4: FINAL_GATE]
   └──(failed == 0 AND unverified == 0) -> [S3: HELL_MODE_R2] -> [S4: FINAL_GATE]
                                               │ (any anomaly -> [B1: FORENSICS])
[S4: FINAL_GATE] -> APPROVED | REJECTED -> (optional) [S5: REGRESSION_DEFENSE_LOOP] -> Fresh Breaker -> [S1]
```

1. **S0 `INIT`:** Build and start the real artifact; lock observable `acceptance_criteria` from CLI help, API contract, or spec. Build or startup failure routes straight to `B1`.
2. **S1 `E2E_BASELINE` (Class 1):** Cold start -> full workflow -> real persistence -> clean exit -> cold restart -> verify state survives; run twice for idempotency. Happy-path pass never suffices—always proceed to `S2`.
3. **S2 `ADVERSARIAL_WAVE`:** Dispatch fresh, **non-forked** read-only **Breaker** subagents with zero shared implementation context to execute **Input Adversary**, **Resilience Breaker**, and **Boundary Defender**. When the target supports isolated instances (separate OS-temp workspace, data dir, and port), run all three Breaker roles **in parallel**; serialize only when the target is a single non-isolatable shared instance and state that explicitly.
4. **B1 `FORENSICS` (on any `FAIL`, `UNVERIFIED`, or anomaly):** Force-invoke **Defect Forensics (MRE)**. If `fail_fast` is `false` and target remains reachable, finish the current wave to surface all MREs in one pass; if `true`, jump to `S4` (`REJECTED`).
5. **S3 `HELL_MODE_R2` (0-bug penalty, only when `S1` + `S2` have 0 `FAIL` and 0 `UNVERIFIED`):** Pick the 3 highest-risk boundaries and execute 3 chained multi-fault probes combining >= 2 simultaneous hostile conditions each (e.g., concurrent writer + mid-write kill + cold restart; symlink + path traversal + Unicode normalization; slow malformed stream + `SIGINT` + same-session retry). Route any failure to `B1`.
6. **S4 `FINAL_GATE`:**
   - `APPROVED`: `failed == 0`, `unverified == 0`, every acceptance criterion proven live, all 6 attack classes met minimums, and `S3` passed 3 chained probes.
   - `REJECTED`: any `FAIL`, any `UNVERIFIED`, or any skipped class/criterion. List all unexecuted items under `unverified_risk_zone` as `UNVERIFIED (FAIL)`.
7. **S5 `REGRESSION_DEFENSE_LOOP` (optional when `enable_defense_loop` is `true` and `S4` is `REJECTED`, max 2 rounds):**
   - Dispatch **Builder** for **Defense Remediation** (`approval_status: "PENDING_FRESH_BREAKER"`).
   - Dispatch a **fresh Breaker** to re-run every failed MRE, `S1`, and `S3` on `touched_boundaries`.
   - Cap at **2 rounds**. If round 2 still returns `REJECTED`, halt, keep `REJECTED`, and report remaining `defect_reports` and `unverified_risk_zone`.

## 3. Mandatory Attack Matrix & Domain Extensions

Design >= 2 distinct hostile probes per class across all 6 classes (min 12 probes):

1. **Happy Path + Persistence:** Cold start -> end-to-end flow -> clean exit -> cold restart -> verify persisted data; run twice for idempotency (zero duplicate records or stale locks).
2. **Edge Cases:** `""`, `"   "`, `0`, `-1`, `null`, exact min/max, `max+1`, `2^63`, `NaN`/`Inf`; 64 KB+ single-line payloads, 0-byte files, 100+ level nesting; quotes `' "`, shell metachars `` ; | & $() ` ``, `\ / ..`, `\x00`, CRLF/LF, RTL overrides, combining marks, emoji.
3. **Negative Testing:** Truncated JSON/YAML/TOML/XML, invalid UTF-8 bytes, wrong types, missing/unknown fields, conflicting CLI flags, wrong `Content-Type`, out-of-order steps, 20+ rapid-fire burst calls.
4. **State & Sequence Corruption:** `parallel_workers` (default `4`) simultaneous writers on shared file/DB/lock/endpoint; `burst_iterations` (default `20`) double-submits/keybursts; mid-flight `SIGINT`/`SIGTERM`/`SIGKILL` or TCP reset + cold restart; mid-session file mutation/deletion.
5. **Permission, Isolation & Escape:** Parent-directory traversal outside `allowed_root_paths`, encoded/mixed `\ /` traversal, symlinks outside `allowed_root_paths`, Windows UNC/drive jumps, case collisions, read-only dirs, missing `$HOME`, unwritable temp, stale dead-PID locks, unauthenticated/wrong-role/cross-tenant calls, untrusted payload command/prompt injection.
6. **Error Recovery & Crash Resilience:** Closed port, DNS failure, HTTP `429`/`500`/`502`, mid-stream TCP reset, slow-drip/malformed SSE; garbled UTF-8, truncated JSONL tail, 0-byte state, wrong schema version. Verify clean degradation, zero hangs, and recovery once healthy.

**Domain Probe Extensions (layer onto Classes 1–6):**
- **CLI / TUI:** Real subprocess + PTY (`ConPTY`/`pty`) — resize storms, fast keybursts, non-UTF8 stdin, piped `isatty=False`, `Ctrl+C` during streaming.
- **HTTP / API / RPC:** Real bound server + HTTP client — oversized body, disconnect mid-response, duplicate idempotency keys, `PATCH`/`DELETE` race.
- **Files / Config / DB:** Real temp disk workspace — atomic-write crash, trailing garbage, symlink escape, concurrent reader/writer, Windows lock contention.
- **AI Agent / Plugins / Tools:** Real sandbox endpoint + real FS — tool-call loop caps, prompt injection in files, malformed tool JSON, partial stream abort, untrusted manifest.

## 4. Probe Role Catalog

- **Input Adversary (Breaker, Classes 2 & 3):**
  - Attack `input_contract` (`parameters_or_fields`, `expected_error_contract`) with >= 2 probes per class.
  - Require structured, actionable errors, expected exit/status codes, zero unhandled stack traces, and zero partial/corrupted writes.
- **Resilience Breaker (Breaker, Classes 4 & 6):**
  - Run concurrent stress (`parallel_workers`, `burst_iterations`) and destructive faults (`SIGINT`/`SIGKILL`, corrupted state, dead dependencies).
  - Verify before/after hashes, row counts, and parse validity after cold restart, then tear down spawned processes and scratch dirs while keeping captured evidence.
- **Boundary Defender (Breaker, Class 5):**
  - Run escape and privilege vectors against disposable sentinel files in a controlled temp workspace.
  - Pass only when blocked cleanly with zero secret/stack leaks and zero side effects outside `allowed_root_paths`.
- **Defect Forensics MRE (Breaker read-only):**
  - Strip non-essential flags/steps down to the smallest deterministic MRE and re-execute live for verbatim `reproduction_raw_output`.
  - Trace backward to the **first bad state** (`file:line`, `violated_invariant`, underlying `mechanism`—never surface symptoms like "returned 500"), assign `severity` (`CRITICAL | HIGH | MEDIUM`), and specify a zero-mock `regression_bar` (Two-Edit Bar).
- **Defense Remediation (Builder ONLY):**
  - Fix only supplied `defect_reports`; never self-approve.
  - Write and run the zero-mock `regression_bar` test **before** editing production code to capture raw **red** output, apply the minimal root-cause patch at `first_bad_state_location`, capture raw **green** output, and emit `approval_status: "PENDING_FRESH_BREAKER"` with `touched_boundaries` and `reverify_mre_ids`.

## 5. Binary Gate Verdict

Return:
- `gate_verdict`: `APPROVED | REJECTED`
- `acceptance_criteria_results`: `[{"criterion", "status": "PASS | FAIL | UNVERIFIED", "supporting_probe_ids"}]`
- `totals`: `{"probes_executed", "passed", "failed", "unverified", "hell_mode_executed"}`
- `defect_reports` and `unverified_risk_zone`: `[{"probe_id", "reason", "gate_effect": "UNVERIFIED = FAIL"}]`
