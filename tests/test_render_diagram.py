"""Zero-mock CLI verification tests for skills/create-diagram/scripts/render_diagram.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "skills" / "create-diagram" / "scripts" / "render_diagram.py"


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

    def test_dependency_metrics_cycle_detection_and_viewer_controls(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            spec = {
                "diagram_type": "architecture",
                "title": "Dependency Review",
                "subtitle": "Cycle & Fan-in/out",
                "zones": [
                    {"id": "z1", "title": "Core", "preset": "platform", "x": 60, "y": 130, "w": 840, "h": 340},
                ],
                "cards": [
                    {
                        "id": "a",
                        "zone": "z1",
                        "title": "Auth",
                        "sub": "auth.py",
                        "badge": "自建",
                        "x": 90,
                        "y": 190,
                        "w": 220,
                        "h": 90,
                        "source": ["src/auth.py:1"],
                    },
                    {
                        "id": "b",
                        "zone": "z1",
                        "title": "Billing",
                        "sub": "billing.py",
                        "badge": "自建",
                        "x": 420,
                        "y": 190,
                        "w": 220,
                        "h": 90,
                        "source": ["src/billing.py:1"],
                    },
                ],
                "connectors": [
                    {
                        "id": "e1",
                        "from": "a",
                        "to": "b",
                        "points": [[310, 220], [420, 220]],
                        "style": "sync",
                        "label": "check",
                        "label_pos": [365, 205],
                    },
                    {
                        "id": "e2",
                        "from": "b",
                        "to": "a",
                        "points": [[420, 260], [310, 260]],
                        "style": "cycle",
                        "label": "circular",
                        "label_pos": [365, 275],
                    },
                ],
                "tour": [
                    {"target": "a", "title": "1. Auth", "body": "Entrypoint module.", "focus": "out"},
                    {"target": "b", "title": "2. Billing", "body": "Creates cycle back to Auth.", "focus": "both"},
                ],
            }
            spec_path = Path(td) / "deps.json"
            spec_path.write_text(json.dumps(spec), encoding="utf-8")
            svg = Path(td) / "deps.svg"
            html_out = Path(td) / "deps.html"
            md_out = Path(td) / "deps.md"
            res = _run_render(
                str(spec_path),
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

            svg_text = svg.read_text(encoding="utf-8")
            self.assertIn("循環依賴", svg_text)

            md_text = md_out.read_text(encoding="utf-8")
            self.assertIn("## Dependency Summary", md_text)
            self.assertIn("| **Auth** | 1 | 1 | Yes |", md_text)

            html_text = html_out.read_text(encoding="utf-8")
            self.assertIn("btn-focus", html_text)
            self.assertIn("btn-filters", html_text)
            self.assertIn("tour-panel", html_text)
            self.assertIn('"in_cycle": true', html_text)
            self.assertIn('"fan_in": 1', html_text)

    def test_strict_rejects_unknown_connector_endpoint_tour_and_drilldown(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            bad_ep = _minimal_arch_spec()
            bad_ep["connectors"] = [{"from": "c1", "to": "ghost", "points": [[310, 220], [400, 220]], "style": "sync"}]
            p1 = root / "bad_ep.json"
            p1.write_text(json.dumps(bad_ep), encoding="utf-8")
            r1 = _run_render(str(p1), "--svg", str(root / "bad_ep.svg"), "--no-png", "--strict")
            self.assertEqual(r1.returncode, 2)
            self.assertIn("unknown element 'ghost'", r1.stderr)

            bad_tour = _minimal_arch_spec()
            bad_tour["tour"] = [{"target": "missing_card", "title": "Bad", "body": "Oops"}]
            p2 = root / "bad_tour.json"
            p2.write_text(json.dumps(bad_tour), encoding="utf-8")
            r2 = _run_render(str(p2), "--svg", str(root / "bad_tour.svg"), "--no-png", "--strict")
            self.assertEqual(r2.returncode, 2)
            self.assertIn("unknown target 'missing_card'", r2.stderr)

            bad_dd = _minimal_arch_spec()
            bad_dd["cards"][0]["drilldown"] = "nonexistent-tab"
            p3 = root / "overview.json"
            p3.write_text(json.dumps(bad_dd), encoding="utf-8")
            r3 = _run_render("--suite", str(p3), "--out-dir", str(root / "suite_bad"), "--no-png", "--strict")
            self.assertEqual(r3.returncode, 2)
            self.assertIn("unknown tab 'nonexistent-tab'", r3.stderr)

    def test_suite_valid_drilldown_emits_svg_cue_and_index_wiring(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            ov = _minimal_arch_spec()
            ov["cards"][0]["drilldown"] = "detail"
            det = _minimal_arch_spec()
            det["title"] = "API Internals"
            p_ov = root / "overview.json"
            p_det = root / "detail.json"
            p_ov.write_text(json.dumps(ov), encoding="utf-8")
            p_det.write_text(json.dumps(det), encoding="utf-8")
            out_dir = root / "suite_ok"
            res = _run_render("--suite", str(p_ov), str(p_det), "--out-dir", str(out_dir), "--no-png", "--strict")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("&#8599;", (out_dir / "overview.svg").read_text(encoding="utf-8"))
            idx_html = (out_dir / "index.html").read_text(encoding="utf-8")
            self.assertIn("breadcrumb-bar", idx_html)
            self.assertIn('"drilldown": "detail"', idx_html)


if __name__ == "__main__":
    unittest.main()
