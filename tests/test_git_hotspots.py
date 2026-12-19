"""Zero-mock CLI verification tests for skills/arch-audit/scripts/git_hotspots.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "skills" / "arch-audit" / "scripts" / "git_hotspots.py"


def _run_hotspots(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
        timeout=30,
    )


def _init_repo(repo: Path) -> None:
    _git(repo, "init")
    _git(repo, "config", "user.email", "test@example.com")
    _git(repo, "config", "user.name", "Test User")


def _commit_files(repo: Path, files: dict[str, str], msg: str) -> None:
    for rel, content in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", msg)


class TestGitHotspotsCLI(unittest.TestCase):
    def test_invalid_numeric_args_exit_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            cases = [
                ("--days", "0"),
                ("--max-commits", "-1"),
                ("--max-files-per-commit", "-1"),
                ("--min-cochange", "0"),
                ("--min-coupling", "1.5"),
                ("--min-coupling", "nan"),
                ("--module-depth", "0"),
                ("--top", "0"),
                ("--regression-tolerance", "-0.1"),
                ("--git-timeout", "0"),
            ]
            for flag, val in cases:
                res = _run_hotspots(td, flag, val)
                self.assertEqual(res.returncode, 2, f"{flag}={val} should exit 2: {res.stdout + res.stderr}")

    def test_since_ref_leading_dash_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            _init_repo(repo)
            _commit_files(repo, {"a.py": "x = 1\n"}, "init")
            res = _run_hotspots(str(repo), "--since-ref=--all")
            self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
            self.assertIn("must not start with '-'", res.stderr)

    def test_coupling_rename_unification_and_compare(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            repo = root / "repo"
            repo.mkdir()
            _init_repo(repo)

            for i in range(3):
                _commit_files(
                    repo,
                    {
                        "pkg_a/old_alpha.py": f"a = {i}\n",
                        "pkg_b/beta.py": f"b = {i}\n",
                    },
                    f"cochange {i}",
                )
            _git(repo, "mv", "pkg_a/old_alpha.py", "pkg_a/new_alpha.py")
            _git(repo, "commit", "-m", "rename alpha")

            base_json = root / "base.json"
            res = _run_hotspots(
                str(repo),
                "--module-depth",
                "1",
                "--min-cochange",
                "3",
                "--json",
                str(base_json),
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            report = json.loads(base_json.read_text(encoding="utf-8"))
            self.assertEqual(report["summary"]["cross_module_coupled_pairs"], 1)
            self.assertEqual(report["summary"]["unified_rename_aliases"], 1)
            pair = report["temporal_coupling"][0]
            self.assertIn("pkg_a/new_alpha.py", (pair["file_a"], pair["file_b"]))

            # Strict compare with mismatched config exits 2
            res_mismatch = _run_hotspots(
                str(repo),
                "--module-depth",
                "2",
                "--compare",
                str(base_json),
                "--strict-compare",
            )
            self.assertEqual(res_mismatch.returncode, 2, res_mismatch.stdout + res_mismatch.stderr)

            # Non-strict compare with mismatch records comparison_valid=False
            cmp_json = root / "cmp.json"
            res_cmp = _run_hotspots(
                str(repo),
                "--module-depth",
                "2",
                "--compare",
                str(base_json),
                "--json",
                str(cmp_json),
            )
            self.assertEqual(res_cmp.returncode, 0, res_cmp.stdout + res_cmp.stderr)
            cmp_report = json.loads(cmp_json.read_text(encoding="utf-8"))
            self.assertFalse(cmp_report["comparison_valid"])

    def test_malformed_baseline_json_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            repo = root / "repo"
            repo.mkdir()
            _init_repo(repo)
            _commit_files(repo, {"a.py": "x = 1\n"}, "init")
            bad = root / "bad.json"
            bad.write_text("{not valid json", encoding="utf-8")
            res = _run_hotspots(str(repo), "--compare", str(bad))
            self.assertEqual(res.returncode, 2, res.stdout + res.stderr)

            bad_schema = root / "bad_schema.json"
            bad_schema.write_text(json.dumps({"summary": {"avg_modules_per_commit": "oops"}}), encoding="utf-8")
            res2 = _run_hotspots(str(repo), "--compare", str(bad_schema))
            self.assertEqual(res2.returncode, 2, res2.stdout + res2.stderr)

    def test_empty_window_reports_zero_commits(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            repo = root / "repo"
            repo.mkdir()
            _init_repo(repo)
            _commit_files(repo, {"a.py": "x = 1\n"}, "init")
            out = root / "out.json"
            res = _run_hotspots(str(repo), "--since-ref", "HEAD", "--json", str(out))
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            report = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(report["summary"]["analyzed_commits"], 0)
            self.assertEqual(report["summary"]["total_coupled_pairs"], 0)


if __name__ == "__main__":
    unittest.main()
