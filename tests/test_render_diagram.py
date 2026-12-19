"""Zero-mock CLI verification tests for skills/arch-diagram/scripts/render_diagram.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "skills" / "arch-diagram" / "scripts" / "render_diagram.py"


def _run_render(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )


def _minimal_arch_spec(source: list[str] | None = None, notes: str = "") -> dict:
    return {
        "diagram_type": "architecture",
        "title": "Sample </script><!-- System",
        "subtitle": "Grounding verification",
        "zones": [
            {
                "id": "z1",
                "title": "Core",
                "preset": "platform",
                "x": 60,
                "y": 130,
                "w": 520,
                "h": 260,
            }
        ],
        "cards": [
            {
                "id": "c1",
                "zone": "z1",
                "title": "API",
                "sub": "HTTP entrypoint",
                "badge": "自建",
                "x": 90,
                "y": 190,
                "w": 220,
                "h": 110,
                "source": source or ["src/api.py:12"],
                "notes": notes or "handles requests",
            }
        ],
        "connectors": [],
    }


class TestRenderDiagramCLI(unittest.TestCase):
    def test_invalid_scale_and_font_wait_exit_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            spec = Path(td) / "s.json"
            spec.write_text(json.dumps(_minimal_arch_spec()), encoding="utf-8")
            svg = Path(td) / "out.svg"
            self.assertEqual(_run_render(str(spec), "--svg", str(svg), "--no-png", "--scale", "0").returncode, 2)
            self.assertEqual(_run_render(str(spec), "--svg", str(svg), "--no-png", "--font-wait-ms", "-1").returncode, 2)

    def test_malformed_or_missing_spec_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            missing = Path(td) / "nope.json"
            svg = Path(td) / "out.svg"
            self.assertEqual(_run_render(str(missing), "--svg", str(svg), "--no-png").returncode, 2)

            bad = Path(td) / "bad.json"
            bad.write_text("[1, 2, 3]", encoding="utf-8")
            res = _run_render(str(bad), "--svg", str(svg), "--no-png")
            self.assertEqual(res.returncode, 2, res.stderr)
            self.assertIn("JSON object", res.stderr)

    def test_absolute_local_source_path_fails_strict_privacy_lint(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            for bad_src in (r"C:\Users\Alice\repo\src\api.py:10", "/Users/alice/repo/src/api.py:10", "/home/alice/api.py:5"):
                spec = Path(td) / "spec.json"
                spec.write_text(json.dumps(_minimal_arch_spec(source=[bad_src])), encoding="utf-8")
                svg = Path(td) / "out.svg"
                res = _run_render(str(spec), "--svg", str(svg), "--no-png", "--strict")
                self.assertEqual(res.returncode, 2, f"expected strict privacy failure for {bad_src}: {res.stderr}")
                self.assertIn("local absolute path", res.stderr)

    def test_single_render_escapes_script_and_writes_html_and_md(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            spec = Path(td) / "spec.json"
            spec.write_text(json.dumps(_minimal_arch_spec(notes="Line\u2028Break </script><!--")), encoding="utf-8")
            svg = Path(td) / "arch.svg"
            html_out = Path(td) / "arch.html"
            md_out = Path(td) / "arch.md"
            res = _run_render(
                str(spec),
                "--svg",
                str(svg),
                "--html",
                str(html_out),
                "--md",
                str(md_out),
                "--no-png",
                "--strict",
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(svg.is_file() and svg.stat().st_size > 0)
            self.assertTrue(md_out.is_file() and "src/api.py:12" in md_out.read_text(encoding="utf-8"))

            html_text = html_out.read_text(encoding="utf-8")
            self.assertIn("\\u2028", html_text)
            self.assertNotIn("Line\u2028Break", html_text)
            self.assertIn("encodeURIComponent", html_text)
            # Embedded JSON must not contain raw closing script tag from spec title/notes
            marker = html_text.find("const TABS = ")
            if marker != -1:
                script_tail = html_text[marker : marker + 800]
                self.assertNotIn("</script>", script_tail.lower())

    def test_suite_mode_handles_slug_collisions_and_emits_index_and_readme(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            d1 = root / "a"
            d2 = root / "b"
            out_dir = root / "out"
            d1.mkdir()
            d2.mkdir()
            s1 = d1 / "view.json"
            s2 = d2 / "view.json"
            s1.write_text(json.dumps(_minimal_arch_spec()), encoding="utf-8")
            s2.write_text(json.dumps(_minimal_arch_spec()), encoding="utf-8")
            res = _run_render("--suite", str(s1), str(s2), "--out-dir", str(out_dir), "--no-png", "--strict")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((out_dir / "view.svg").is_file())
            self.assertTrue((out_dir / "view-2.svg").is_file())
            self.assertTrue((out_dir / "index.html").is_file())
            self.assertTrue((out_dir / "README.md").is_file())


if __name__ == "__main__":
    unittest.main()
