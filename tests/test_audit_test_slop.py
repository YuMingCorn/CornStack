"""Zero-mock CLI verification tests for skills/test-slop-audit/scripts/audit_test_slop.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "skills" / "test-slop-audit" / "scripts" / "audit_test_slop.py"


def _run_auditor(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )


class TestAuditTestSlopCLI(unittest.TestCase):
    def test_empty_directory_is_unverified_not_approved(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            res = _run_auditor(td, "--strict", "--json")
            self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["verdict"], "UNVERIFIED")
            self.assertEqual(payload["total_tests"], 0)

    def test_invalid_mock_ratio_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            for bad in ("-0.1", "nan", "inf"):
                res = _run_auditor(td, "--max-mock-ratio", bad)
                self.assertEqual(res.returncode, 2, f"expected exit 2 for {bad}: {res.stdout + res.stderr}")

    def test_python_clean_suite_approved(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            test_file = Path(td) / "test_sample.py"
            test_file.write_text(
                "def test_add():\n"
                "    assert 1 + 2 == 3\n",
                encoding="utf-8",
            )
            res = _run_auditor(td, "--strict", "--json")
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["verdict"], "APPROVED")
            self.assertEqual(payload["total_tests"], 1)

    def test_python_slop_patterns_detected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            test_file = Path(td) / "test_slop.py"
            test_file.write_text(
                "from unittest.mock import patch as p\n"
                "def check_config():\n"
                "    return True\n"
                "def test_aliased_mock_and_swallow():\n"
                "    with p('os.getcwd'):\n"
                "        try:\n"
                "            check_config()\n"
                "        except Exception:\n"
                "            ...\n"
                "def test_helper_only_not_assertion():\n"
                "    check_config()\n"
                "def test_tautology():\n"
                "    x = 5\n"
                "    assert x or True\n",
                encoding="utf-8",
            )
            res = _run_auditor(td, "--strict", "--json")
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["verdict"], "REJECTED")
            self.assertEqual(payload["non_e2e_mock_hits"], 1)
            self.assertEqual(payload["non_e2e_mock_imports"], 1)
            self.assertGreaterEqual(payload["swallowed_except_hits"], 1)
            self.assertGreaterEqual(payload["tautology_hits"], 1)
            self.assertGreaterEqual(payload["assertionless_tests"], 1)

    def test_e2e_mock_import_breaches_gate(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            e2e = Path(td) / "e2e"
            e2e.mkdir()
            (e2e / "test_flow.py").write_text(
                "from unittest.mock import MagicMock\n"
                "def test_flow():\n"
                "    assert MagicMock() is not None\n",
                encoding="utf-8",
            )
            res = _run_auditor(str(e2e), "--e2e-dir", str(e2e), "--strict", "--json")
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertGreaterEqual(payload["e2e_mock_hits"], 2)

    def test_js_comments_ignored_and_tautology_and_empty_catch_caught(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            js_file = Path(td) / "app.test.ts"
            js_file.write_text(
                "/*\n"
                "jest.mock('./ignored');\n"
                "*/\n"
                "it('bad', () => {\n"
                "  try { doWork(); } catch (e) {}\n"
                "  expect(val).toBe(val);\n"
                "});\n"
                "it.skip('skipped', () => { expect(1).toBe(2); });\n",
                encoding="utf-8",
            )
            res = _run_auditor(td, "--strict", "--json")
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["non_e2e_mock_hits"], 0)
            self.assertEqual(payload["tautology_hits"], 1)
            self.assertEqual(payload["swallowed_except_hits"], 1)
            kinds = {f["kind"] for f in payload["findings"]}
            self.assertIn("skipped_test", kinds)

    def test_rust_partial_coverage_and_tautology_reported(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rs_file = Path(td) / "smoke_test.rs"
            rs_file.write_text(
                "#[test]\n"
                "#[ignore]\n"
                "fn test_bad() {\n"
                "    assert!(true);\n"
                "}\n",
                encoding="utf-8",
            )
            res = _run_auditor(td, "--strict", "--json")
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            payload = json.loads(res.stdout)
            self.assertEqual(payload["partial_language_files"], 1)
            self.assertEqual(payload["tautology_hits"], 1)
            kinds = {f["kind"] for f in payload["findings"]}
            self.assertIn("partial_language_coverage", kinds)
            self.assertIn("skipped_test", kinds)


if __name__ == "__main__":
    unittest.main()
