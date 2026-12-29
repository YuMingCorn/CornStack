# Static Test-Slop Audit (Zero-Script Native Search)

Audit an existing test suite before trusting its green checkmarks. Operate **read-only by default**: report violations and concrete behavior-driven replacements; edit or delete tests only when explicitly asked.

## 1. Locate Test Files & Count Real Tests

Auto-detect test directories and files (`tests/`, `test/`, `__tests__/`, `*_test.*`, `*.test.*`, `*.spec.*`) when no path is given. Use native search (`rg`, `Grep`, or `Select-String`) to inventory test functions across languages (`def test_`, `it(`, `test(`, `func Test`, `#[test]`).

- Capture exact file paths and test function counts from native search output.
- If **zero test files or zero real test cases** exist, stop immediately and return `UNVERIFIED` (treated identically to `FAIL` at the release gate).

## 2. Hunt Slop Patterns Natively

Search detected test files natively for all five structural slop classes (zero external scripts):

1. **Mocked SUTs & integration seams** (`patch(`, `MagicMock`, `AsyncMock`, `monkeypatch`, `jest.mock`, `vi.mock`, `sinon.stub`):
   - *Why it lies:* Tests the mock script rather than real I/O, serialization, locking, or wiring; strictly forbidden in E2E/integration suites.
   - *Replacement:* Drive the real component against a temp directory, bound local socket/server, or real subprocess.
2. **Private call-order spies** (`assert_called`, `assert_called_once_with`, `assert_has_calls`, `toHaveBeenCalled`, `toHaveBeenCalledWith`):
   - *Why it lies:* Locks in private names and call order without verifying actual state or output.
   - *Replacement:* Assert observable boundary outputs—return values, exit codes, persisted disk state, or wire payloads.
3. **Tautological or missing assertions** (`assert True`, `is not None` / `toBeDefined()` alone, `fn(x) == fn(x)`, asserting mock returns, or test bodies with zero assertions / error checks like `pytest.raises`, `expect`, `assertThrows`, `t.Error`):
   - *Why it lies:* Remains green even when behavior is completely broken.
   - *Replacement:* Independently derive concrete expected values and explicit error contracts from the spec.
4. **Swallowed errors & silent skips** (`except Exception: pass`, `except: pass`, empty `catch {}`, unconditional `pytest.skip` / `xit` / `test.skip`):
   - *Why it lies:* Hides crashes behind green or skipped test counts.
   - *Replacement:* Let unexpected errors fail loudly and assert exact error types, status codes, or exit codes.
5. **Coverage skew (manual inspection):**
   - *Why it lies:* Happy-path monoculture or hundreds of brittle mocked unit tests miss malformed, boundary, concurrent, and crash-recovery failures.
   - *Replacement:* Reserve unit tests for pure algorithms, parsers, and state invariants; invest primary budget in zero-mock E2E and hostile boundary probes.

## 3. Judge Every Finding by the Two-Edit Bar

Evaluate each flagged test against two imagined code changes:

1. **Break observable behavior** (wrong return value, dropped side effect, broken error handling, lost persistence) -> test **must go red**. If it stays green, classify as `REJECTED (SLOP)`.
2. **Refactor internals** while preserving observable behavior -> test **must stay green**. If it breaks, classify as `REJECTED (IMPLEMENTATION-COUPLED SLOP)`.

## 4. Verdict & Output Contract

- **Verdict:**
  - `CLEAN`: >= 1 real test scanned, 0 blocking slop violations (zero mocks/spies in E2E/integration, no tautologies, no swallowed errors).
  - `SLOP DETECTED`: any Two-Edit Bar failure, mocked E2E SUT, private spy, tautology, or swallowed error.
  - `UNVERIFIED`: 0 tests found or test suite unreadable (counts as `FAIL`).
- **Evidence & Findings Table:**
  - Record the exact native search commands run and total scanned test files/functions.
  - List every violation as `path:line | Slop Class | Two-Edit Bar Failure (Why It Lies) | Concrete Zero-Mock Replacement`.
  - When asked to fix, rewrite only flagged slop tests against real boundaries and re-run the suite verbatim.

Follow up a `CLEAN` static suite with live black-box verification against the real built artifact before approving a release.
