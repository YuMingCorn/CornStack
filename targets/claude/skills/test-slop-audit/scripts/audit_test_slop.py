#!/usr/bin/env python3
"""Static structural auditor for AI test slop and mock abuse.

Scans Python (via AST) and JS/TS/Go/Rust (via regex) test suites for:
- Zero-mock breaches in E2E directories
- Implementation spies (assert_called*, toHaveBeenCalled*)
- Tautological assertions (assert True, assert x == x)
- Swallowed exceptions (except ...: pass)
- Assertion-less test functions
- Excessive mock/patch density across unit tests
"""

from __future__ import annotations

import argparse
import ast
import json
import math
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

MOCK_CALL_NAMES = frozenset(
    {
        "Mock",
        "MagicMock",
        "AsyncMock",
        "NonCallableMock",
        "NonCallableMagicMock",
        "PropertyMock",
        "create_autospec",
        "patch",
    }
)

MOCK_ATTR_NAMES = frozenset(
    {
        "setattr",
        "setitem",
        "patch",
        "object",
        "dict",
        "multiple",
    }
)

MOCK_RECEIVERS = frozenset({"monkeypatch", "mocker", "mock", "patch"})

SPY_ATTR_PREFIXES = (
    "assert_called",
    "assert_any_call",
    "assert_has_calls",
    "assert_not_called",
)

ASSERT_CALL_PREFIXES = (
    "assert",
    "expect",
    "raises",
    "warns",
    "fail",
    "wait_until",
    "wait_for",
)

JS_TS_EXTS = frozenset({".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs"})
GO_RUST_EXTS = frozenset({".go", ".rs"})

JS_MOCK_RE = re.compile(
    r"\b(?:jest|vi|sinon)\s*\.\s*(?:mock|spyOn|fn|stub|fake)\b|\bmockImplementation\b|\bmockReturnValue\b"
)
JS_SPY_RE = re.compile(r"\.\s*(?:toHaveBeenCalled|toHaveBeenCalledWith|toHaveBeenCalledTimes)\b")
JS_TAUTOLOGY_RE = re.compile(
    r"expect\s*\(\s*(?:true|false|1|0)\s*\)\s*\.\s*toBe\s*\(\s*(?:true|false|1|0)\s*\)"
    r"|expect\s*\(\s*([A-Za-z_$][\w$]*)\s*\)\s*\.\s*(?:toBe|toEqual|toStrictEqual)\s*\(\s*\1\s*\)"
)
JS_EMPTY_CATCH_RE = re.compile(r"\bcatch\s*(?:\([^)]*\))?\s*\{\s*\}")
JS_SKIP_RE = re.compile(r"\b(?:it|test|describe)\s*\.\s*skip\s*\(")
JS_BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
JS_TEST_RE = re.compile(r"\b(?:it|test)\s*\(")
GO_TEST_RE = re.compile(r"^func\s+Test\w+\s*\(", re.MULTILINE)
GO_SKIP_RE = re.compile(r"\bt\.Skip(?:f|Now)?\s*\(")
RUST_TEST_RE = re.compile(r"#\[(?:tokio::)?test\]")
RUST_IGNORE_RE = re.compile(r"#\[ignore\b")
RUST_TAUTOLOGY_RE = re.compile(r"\bassert!\s*\(\s*true\s*\)|\bassert_eq!\s*\(\s*([A-Za-z_]\w*)\s*,\s*\1\s*\)")


@dataclass
class Finding:
    file: str
    line: int
    kind: str
    severity: str  # "error" | "warn"
    detail: str


@dataclass
class SuiteMetrics:
    files_scanned: int = 0
    total_tests: int = 0
    e2e_tests: int = 0
    non_e2e_tests: int = 0
    e2e_mock_hits: int = 0
    non_e2e_mock_hits: int = 0
    non_e2e_mock_imports: int = 0
    spy_hits: int = 0
    tautology_hits: int = 0
    swallowed_except_hits: int = 0
    assertionless_tests: int = 0
    weak_not_none_only_tests: int = 0
    partial_language_files: int = 0
    findings: list[Finding] = field(default_factory=list)


def _is_under(path: Path, parent: Path | None) -> bool:
    if parent is None:
        return False
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _is_test_file(path: Path) -> bool:
    name = path.name
    if path.suffix == ".py":
        return name.startswith("test_") or name.endswith("_test.py") or name == "conftest.py"
    if path.suffix in JS_TS_EXTS:
        return ".test." in name or ".spec." in name
    if path.suffix == ".go":
        return name.endswith("_test.go")
    if path.suffix == ".rs":
        return "test" in name or "tests" in path.parts
    return False


def _expr_equal(left: ast.expr, right: ast.expr) -> bool:
    return ast.dump(left, include_attributes=False) == ast.dump(right, include_attributes=False)


def _is_tautological_assert(node: ast.Assert) -> str | None:
    test = node.test
    if isinstance(test, ast.Constant) and bool(test.value) is True:
        if test.value is True:
            return "assert True"
        return f"assert constant truthy ({test.value!r})"
    if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
        if isinstance(test.operand, ast.Constant) and bool(test.operand.value) is False:
            return f"assert not {test.operand.value!r}"
        if isinstance(test.operand, ast.Compare) and len(test.operand.ops) == 1 and len(test.operand.comparators) == 1:
            op = test.operand.ops[0]
            comp = test.operand.comparators[0]
            if isinstance(op, (ast.NotEq, ast.IsNot)) and _expr_equal(test.operand.left, comp):
                return f"tautological negated compare ({ast.unparse(test)})"
    if isinstance(test, ast.BoolOp) and isinstance(test.op, ast.Or):
        if any(isinstance(v, ast.Constant) and bool(v.value) is True for v in test.values):
            return f"tautological or-truthy ({ast.unparse(test)})"
    if isinstance(test, ast.Compare) and len(test.ops) == 1 and len(test.comparators) == 1:
        op = test.ops[0]
        comp = test.comparators[0]
        if isinstance(op, (ast.Eq, ast.Is)) and _expr_equal(test.left, comp):
            return f"tautological compare ({ast.unparse(test)})"
    return None


def _is_weak_not_none_assert(node: ast.Assert) -> bool:
    test = node.test
    if isinstance(test, ast.Compare) and len(test.ops) == 1 and len(test.comparators) == 1:
        if isinstance(test.ops[0], ast.IsNot):
            comp = test.comparators[0]
            if isinstance(comp, ast.Constant) and comp.value is None:
                # Plain `assert x is not None` or `assert obj.field is not None` is weak;
                # `assert re.search(pat, out) is not None` or `assert locate(term, text) is not None` checks content.
                return isinstance(test.left, (ast.Name, ast.Attribute))
    return False


def _try_raises_on_no_error(try_node: ast.Try) -> bool:
    """Return True if try body explicitly fails when no exception is raised (idiomatic negative test)."""
    for stmt in try_node.body:
        if isinstance(stmt, ast.Raise):
            return True
        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
            _, name = _call_name(stmt.value)
            if name and name.lower() in {"fail", "assertionerror"}:
                return True
    return False


def _is_broad_handler(handler: ast.ExceptHandler) -> bool:
    if handler.type is None:
        return True
    if isinstance(handler.type, ast.Name):
        return handler.type.id in {"Exception", "BaseException"}
    if isinstance(handler.type, ast.Tuple):
        return any(
            isinstance(elt, ast.Name) and elt.id in {"Exception", "BaseException"}
            for elt in handler.type.elts
        )
    return False


def _is_swallow_only_body(body: list[ast.stmt]) -> bool:
    if len(body) != 1:
        return False
    stmt = body[0]
    if isinstance(stmt, ast.Pass):
        return True
    if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and stmt.value.value is Ellipsis:
        return True
    if isinstance(stmt, ast.Continue):
        return True
    if isinstance(stmt, ast.Return) and stmt.value is None:
        return True
    return False


def _collect_swallowed_excepts(node: ast.AST, in_finally: bool = False) -> list[ast.ExceptHandler]:
    hits: list[ast.ExceptHandler] = []
    if isinstance(node, ast.Try):
        for child in node.body:
            hits.extend(_collect_swallowed_excepts(child, in_finally))
        expected_error_idiom = _try_raises_on_no_error(node)
        for handler in node.handlers:
            if not in_finally and _is_swallow_only_body(handler.body):
                if _is_broad_handler(handler) or not expected_error_idiom:
                    hits.append(handler)
            for child in handler.body:
                hits.extend(_collect_swallowed_excepts(child, in_finally))
        for child in node.orelse:
            hits.extend(_collect_swallowed_excepts(child, in_finally))
        for child in node.finalbody:
            hits.extend(_collect_swallowed_excepts(child, True))
        return hits
    for child in ast.iter_child_nodes(node):
        hits.extend(_collect_swallowed_excepts(child, in_finally))
    return hits


def _call_name(node: ast.Call) -> tuple[str | None, str | None]:
    func = node.func
    if isinstance(func, ast.Name):
        return None, func.id
    if isinstance(func, ast.Attribute):
        recv = func.value.id if isinstance(func.value, ast.Name) else None
        return recv, func.attr
    return None, None


def _has_observable_check(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> tuple[bool, bool]:
    """Return (has_any_check, only_weak_not_none)."""
    asserts: list[ast.Assert] = []
    other_checks = False
    for child in ast.walk(fn):
        if isinstance(child, ast.Assert):
            asserts.append(child)
        elif isinstance(child, ast.Call):
            _, name = _call_name(child)
            if name:
                low = name.lower()
                if any(low.startswith(p) for p in ASSERT_CALL_PREFIXES):
                    other_checks = True
    if not asserts and not other_checks:
        return False, False
    if asserts and not other_checks and all(_is_weak_not_none_assert(a) for a in asserts):
        return True, True
    return True, False


def _scan_python(path: Path, is_e2e: bool, metrics: SuiteMetrics) -> None:
    try:
        source = path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        metrics.findings.append(
            Finding(str(path), exc.lineno or 1, "syntax_error", "error", f"cannot parse: {exc.msg}")
        )
        return

    rel = str(path)
    aliased_mock_calls: dict[str, str] = {}
    aliased_mock_modules: set[str] = set()

    # Pre-pass: collect aliased mock imports so `from unittest.mock import patch as p; p(...)` is caught.
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and "unittest.mock" in node.module:
            for alias in node.names:
                bound = alias.asname or alias.name
                if alias.name in MOCK_CALL_NAMES:
                    aliased_mock_calls[bound] = alias.name
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "unittest.mock" or alias.name.endswith(".mock"):
                    bound = alias.asname or alias.name.split(".")[-1]
                    aliased_mock_modules.add(bound)

    for node in ast.walk(tree):
        # 1. Mock imports (E2E breach immediately; non-E2E tracked separately to avoid double-counting calls)
        if isinstance(node, ast.ImportFrom) and node.module and "unittest.mock" in node.module:
            if is_e2e:
                metrics.e2e_mock_hits += 1
                metrics.findings.append(
                    Finding(rel, node.lineno, "e2e_mock_breach", "error", f"import from {node.module} inside E2E suite")
                )
            else:
                metrics.non_e2e_mock_imports += 1
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "unittest.mock" or alias.name.endswith(".mock"):
                    if is_e2e:
                        metrics.e2e_mock_hits += 1
                        metrics.findings.append(
                            Finding(rel, node.lineno, "e2e_mock_breach", "error", f"import {alias.name} inside E2E suite")
                        )
                    else:
                        metrics.non_e2e_mock_imports += 1

        # 2. Mock / spy calls
        if isinstance(node, ast.Call):
            recv, name = _call_name(node)
            is_mock_call = (
                name in MOCK_CALL_NAMES
                or name in aliased_mock_calls
                or (recv in MOCK_RECEIVERS and name in MOCK_ATTR_NAMES)
                or (recv in aliased_mock_modules and name in MOCK_CALL_NAMES)
            )
            if is_mock_call:
                if is_e2e:
                    metrics.e2e_mock_hits += 1
                    metrics.findings.append(
                        Finding(rel, node.lineno, "e2e_mock_breach", "error", f"mock/patch call '{recv + '.' if recv else ''}{name}' inside E2E suite")
                    )
                else:
                    metrics.non_e2e_mock_hits += 1
            if name and any(name.startswith(prefix) for prefix in SPY_ATTR_PREFIXES):
                metrics.spy_hits += 1
                sev = "error" if is_e2e else "warn"
                metrics.findings.append(
                    Finding(rel, node.lineno, "implementation_spy", sev, f"call spy '{name}' pins internal call mechanics")
                )

        # 3. Test function checks
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test_"):
            metrics.total_tests += 1
            if is_e2e:
                metrics.e2e_tests += 1
            else:
                metrics.non_e2e_tests += 1

            has_check, only_weak = _has_observable_check(node)
            if not has_check:
                metrics.assertionless_tests += 1
                metrics.findings.append(
                    Finding(rel, node.lineno, "assertionless_test", "error", f"{node.name} has no assert or raises check")
                )
            elif only_weak:
                metrics.weak_not_none_only_tests += 1
                metrics.findings.append(
                    Finding(rel, node.lineno, "weak_not_none_only", "warn", f"{node.name} only asserts 'is not None'")
                )

            # Inspect inside test body for tautologies and swallowed exceptions
            for child in ast.walk(node):
                if isinstance(child, ast.Assert):
                    reason = _is_tautological_assert(child)
                    if reason:
                        metrics.tautology_hits += 1
                        metrics.findings.append(
                            Finding(rel, child.lineno, "tautology", "error", f"{node.name}: {reason}")
                        )
            for handler in _collect_swallowed_excepts(node):
                metrics.swallowed_except_hits += 1
                swallow_kind = "pass"
                if handler.body:
                    stmt = handler.body[0]
                    if isinstance(stmt, ast.Return):
                        swallow_kind = "return"
                    elif isinstance(stmt, ast.Continue):
                        swallow_kind = "continue"
                    elif isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Constant) and stmt.value.value is Ellipsis:
                        swallow_kind = "..."
                metrics.findings.append(
                    Finding(rel, handler.lineno, "swallowed_exception", "error", f"{node.name}: except ...: {swallow_kind} hides failures")
                )


def _strip_block_comments_preserve_lines(text: str) -> str:
    return JS_BLOCK_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def _scan_js_ts(path: Path, is_e2e: bool, metrics: SuiteMetrics) -> None:
    raw_text = path.read_text(encoding="utf-8", errors="replace")
    text = _strip_block_comments_preserve_lines(raw_text)
    rel = str(path)
    tests_in_file = len(JS_TEST_RE.findall(text))
    metrics.total_tests += tests_in_file
    if is_e2e:
        metrics.e2e_tests += tests_in_file
    else:
        metrics.non_e2e_tests += tests_in_file

    for idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("//") or stripped.startswith("*"):
            continue
        if JS_MOCK_RE.search(line):
            if is_e2e:
                metrics.e2e_mock_hits += 1
                metrics.findings.append(Finding(rel, idx, "e2e_mock_breach", "error", stripped[:100]))
            else:
                metrics.non_e2e_mock_hits += 1
        if JS_SPY_RE.search(line):
            metrics.spy_hits += 1
            sev = "error" if is_e2e else "warn"
            metrics.findings.append(Finding(rel, idx, "implementation_spy", sev, stripped[:100]))
        if JS_TAUTOLOGY_RE.search(line):
            metrics.tautology_hits += 1
            metrics.findings.append(Finding(rel, idx, "tautology", "error", stripped[:100]))
        if JS_EMPTY_CATCH_RE.search(line):
            metrics.swallowed_except_hits += 1
            metrics.findings.append(Finding(rel, idx, "swallowed_exception", "error", stripped[:100]))
        if JS_SKIP_RE.search(line):
            metrics.findings.append(Finding(rel, idx, "skipped_test", "warn", stripped[:100]))


def _scan_go_rust(path: Path, is_e2e: bool, metrics: SuiteMetrics) -> None:
    raw_text = path.read_text(encoding="utf-8", errors="replace")
    text = _strip_block_comments_preserve_lines(raw_text)
    rel = str(path)
    is_go = path.suffix == ".go"
    count = len(GO_TEST_RE.findall(text)) if is_go else len(RUST_TEST_RE.findall(text))
    metrics.total_tests += count
    metrics.partial_language_files += 1
    if is_e2e:
        metrics.e2e_tests += count
    else:
        metrics.non_e2e_tests += count

    lang = "Go" if is_go else "Rust"
    metrics.findings.append(
        Finding(rel, 1, "partial_language_coverage", "warn", f"{lang} regex-only scan (manual Two-Edit Bar review required)")
    )
    for idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("//"):
            continue
        if is_go and GO_SKIP_RE.search(line):
            metrics.findings.append(Finding(rel, idx, "skipped_test", "warn", stripped[:100]))
        elif not is_go:
            if RUST_IGNORE_RE.search(line):
                metrics.findings.append(Finding(rel, idx, "skipped_test", "warn", stripped[:100]))
            if RUST_TAUTOLOGY_RE.search(line):
                metrics.tautology_hits += 1
                metrics.findings.append(Finding(rel, idx, "tautology", "error", stripped[:100]))


def scan_paths(paths: list[Path], e2e_dir: Path | None) -> SuiteMetrics:
    metrics = SuiteMetrics()
    seen: set[Path] = set()
    files: list[Path] = []
    for root in paths:
        if root.is_file():
            files.append(root)
        elif root.is_dir():
            for candidate in sorted(root.rglob("*")):
                if candidate.is_file() and _is_test_file(candidate):
                    if any(part in {".git", "node_modules", ".venv", "__pycache__", "dist", "build"} for part in candidate.parts):
                        continue
                    files.append(candidate)

    for path in files:
        resolved = path.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        metrics.files_scanned += 1
        is_e2e = _is_under(path, e2e_dir)
        if path.suffix == ".py":
            _scan_python(path, is_e2e, metrics)
        elif path.suffix in JS_TS_EXTS:
            _scan_js_ts(path, is_e2e, metrics)
        elif path.suffix in GO_RUST_EXTS:
            _scan_go_rust(path, is_e2e, metrics)
    return metrics


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit test suites for AI slop, mock abuse, and weak assertions.")
    parser.add_argument("paths", nargs="+", type=Path, help="Test directories or files to scan.")
    parser.add_argument("--e2e-dir", type=Path, default=None, help="Directory where zero mocks and zero spies are enforced.")
    parser.add_argument("--max-mock-ratio", type=float, default=0.5, help="Max mock sites per non-E2E test in --strict mode (default: 0.5).")
    parser.add_argument("--strict", action="store_true", help="Exit 1 when hard slop violations or threshold breaches are found, or 2 when UNVERIFIED (0 tests found).")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    if not math.isfinite(args.max_mock_ratio) or args.max_mock_ratio < 0.0:
        print(f"error: --max-mock-ratio must be a finite non-negative number (got {args.max_mock_ratio!r})", file=sys.stderr)
        return 2

    missing = [str(p) for p in args.paths if not p.exists()]
    if missing:
        print(f"error: path(s) not found: {', '.join(missing)}", file=sys.stderr)
        return 2

    metrics = scan_paths(args.paths, args.e2e_dir)
    mock_ratio = (metrics.non_e2e_mock_hits / metrics.non_e2e_tests) if metrics.non_e2e_tests else 0.0
    hard_errors = [f for f in metrics.findings if f.severity == "error"]
    ratio_breach = metrics.non_e2e_tests > 0 and mock_ratio > args.max_mock_ratio

    if metrics.files_scanned == 0 or metrics.total_tests == 0:
        verdict = "UNVERIFIED"
    elif hard_errors or ratio_breach:
        verdict = "REJECTED"
    else:
        verdict = "APPROVED"

    if args.json:
        payload = asdict(metrics)
        payload["non_e2e_mock_ratio"] = round(mock_ratio, 3)
        payload["ratio_breach"] = ratio_breach
        payload["verdict"] = verdict
        print(json.dumps(payload, indent=2))
    else:
        print(f"=== Test Slop Audit: {verdict} ===")
        print(
            f"Files: {metrics.files_scanned} | Tests: {metrics.total_tests} "
            f"(E2E: {metrics.e2e_tests}, Non-E2E: {metrics.non_e2e_tests})"
        )
        print(
            f"E2E Mock Breaches: {metrics.e2e_mock_hits} | Non-E2E Mock Sites: {metrics.non_e2e_mock_hits} "
            f"(ratio: {mock_ratio:.2f}, limit: {args.max_mock_ratio:.2f})"
        )
        print(
            f"Spies: {metrics.spy_hits} | Tautologies: {metrics.tautology_hits} | "
            f"Swallowed Except: {metrics.swallowed_except_hits} | "
            f"Assertionless: {metrics.assertionless_tests} | Weak-Only: {metrics.weak_not_none_only_tests}"
        )
        if verdict == "UNVERIFIED":
            print("[UNVERIFIED] no test functions found in scanned path(s); empty suite cannot be APPROVED")
        if metrics.partial_language_files > 0:
            print(f"[WARN] {metrics.partial_language_files} Go/Rust file(s) used partial regex coverage; manual review required")
        if ratio_breach:
            print(f"[ERROR] non_e2e_mock_ratio {mock_ratio:.2f} exceeds limit {args.max_mock_ratio:.2f}")
        for f in metrics.findings[:50]:
            print(f"[{f.severity.upper()}] {f.kind}: {f.file}:{f.line} ({f.detail})")
        if len(metrics.findings) > 50:
            print(f"... and {len(metrics.findings) - 50} more findings (use --json for full list)")

    if args.strict:
        if verdict == "UNVERIFIED":
            return 2
        if verdict == "REJECTED":
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
