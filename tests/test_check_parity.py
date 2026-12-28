"""Zero-mock CLI verification tests for check.ps1 section-scoped index parity and per-layer count parity."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_SCRIPT = REPO_ROOT / "check.ps1"


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.replace("\r\n", "\n"), encoding="utf-8", newline="\n")


def _build_minimal_repo(root: Path) -> None:
    """Create a minimal valid corn-stack-shaped repository fixture."""
    _write(
        root / "agents" / "corn-checker.md",
        "---\n"
        "name: corn-checker\n"
        'description: "Read-only verifier."\n'
        "subagent: true\n"
        "mainAgent: false\n"
        "tools:\n"
        "  - read_file\n"
        "---\n\n"
        "Verify work.\n",
    )

    _write(
        root / "skills" / "corn-mode" / "playbooks" / "build.md",
        "# Playbook: Build\n\nImplement and verify.\n",
    )

    _write(
        root / "skills" / "corn-mode" / "SKILL.md",
        "---\n"
        "name: corn-mode\n"
        'description: "Entrypoint router. Use only when the user types /corn-mode."\n'
        "disable-model-invocation: true\n"
        "---\n\n"
        "# Corn Mode\n\n"
        "## Intent & Playbook Router\n\n"
        "| Intent | Route To |\n"
        "|---|---|\n"
        "| Build | [`playbooks/build.md`](playbooks/build.md) |\n"
        "| Sample | `../sample-skill/SKILL.md` |\n\n"
        "## Principles Index\n\n"
        "| Principle | Leaf Skill | Core Rule |\n"
        "|---|---|---|\n"
        "| **Alpha Rule** | `../principle-alpha/SKILL.md` | Follow alpha rule. |\n\n"
        "## Reply Contract\n\n"
        "Keep replies concise.\n",
    )

    _write(
        root / "skills" / "sample-skill" / "SKILL.md",
        "---\n"
        "name: sample-skill\n"
        'description: "Sample standalone skill. Use only when the user types /sample-skill."\n'
        "disable-model-invocation: true\n"
        "---\n\n"
        "# Sample Skill\n\n"
        "Do sample work.\n",
    )

    _write(
        root / "skills" / "principle-alpha" / "SKILL.md",
        "---\n"
        "name: principle-alpha\n"
        'description: "Alpha principle. Use only when the user types /principle-alpha."\n'
        "disable-model-invocation: true\n"
        "---\n\n"
        "# Alpha Rule\n\n"
        "## The Principle\n\n"
        "Always check alpha.\n",
    )

    desc = (
        "4-layer agent stack with 1 role-based subagents, 1 reusable principles, "
        "1 playbooks, and 1 standalone skills."
    )
    _write(
        root / "plugin.json",
        json.dumps(
            {
                "name": "corn-stack",
                "version": "0.5.0",
                "description": desc,
            },
            indent=2,
        )
        + "\n",
    )
    _write(
        root / ".claude-plugin" / "marketplace.json",
        json.dumps(
            {
                "name": "corn-stack-marketplace",
                "plugins": [
                    {
                        "name": "corn-stack",
                        "version": "0.5.0",
                        "description": desc,
                        "source": "./targets/claude",
                    }
                ],
            },
            indent=2,
        )
        + "\n",
    )

    _write(
        root / "README.md",
        "# corn-stack `v0.5.0`\n\n"
        "1 subagents and 3 skills in Agent Skills format.\n"
        "Layers: 1 playbooks, 1 standalone skills, 1 reusable principles.\n"
        "Agents: `corn-checker`.\n"
        "Skills: `/corn-mode`, `/sample-skill`, `/principle-alpha`.\n\n"
        "### Skills (1)\n\n"
        "### Principles (1)\n",
    )

    _write(
        root / "README.zh-TW.md",
        "# corn-stack `v0.5.0`\n\n"
        "1 \u500b subagent \u8207 3 \u500b skill\uff0cAgent Skills \u683c\u5f0f\u3002\n"
        "\u5206\u5c64\uff1a1 \u500b playbook\u30011 \u500b\u7368\u7acb skill\u30011 \u500b\u53ef\u8907\u7528\u539f\u5247\u3002\n"
        "Agents: `corn-checker`\u3002\n"
        "Skills: `/corn-mode`\u3001`/sample-skill`\u3001`/principle-alpha`\u3002\n\n"
        "### Skills\uff081\uff09\n\n"
        "### Principles\uff081\uff09\n",
    )


def _run_check(repo_root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(CHECK_SCRIPT),
            "-RepoRoot",
            str(repo_root),
            "-SkipTargetsDiff",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )


class TestCheckPs1ParityCLI(unittest.TestCase):
    def test_valid_minimal_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _build_minimal_repo(root)
            res = _run_check(root)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("PASS", res.stdout)

    def test_principle_pointer_outside_principles_index_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _build_minimal_repo(root)
            cm = root / "skills" / "corn-mode" / "SKILL.md"
            cm.write_text(
                "---\n"
                "name: corn-mode\n"
                'description: "Entrypoint router. Use only when the user types /corn-mode."\n'
                "disable-model-invocation: true\n"
                "---\n\n"
                "# Corn Mode\n\n"
                "## Intent & Playbook Router\n\n"
                "| Intent | Route To |\n"
                "|---|---|\n"
                "| Build | [`playbooks/build.md`](playbooks/build.md) |\n"
                "| Sample | `../sample-skill/SKILL.md` |\n"
                "| Misplaced | `../principle-alpha/SKILL.md` |\n\n"
                "## Principles Index\n\n"
                "| Principle | Leaf Skill | Core Rule |\n"
                "|---|---|---|\n\n"
                "## Reply Contract\n\n"
                "Keep replies concise.\n",
                encoding="utf-8",
                newline="\n",
            )
            res = _run_check(root)
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertIn("'## Principles Index' missing entry for '../principle-alpha/SKILL.md'", res.stdout)

    def test_principle_index_title_mismatch_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _build_minimal_repo(root)
            cm = root / "skills" / "corn-mode" / "SKILL.md"
            text = cm.read_text(encoding="utf-8").replace("**Alpha Rule**", "**Alpha rule**")
            cm.write_text(text, encoding="utf-8", newline="\n")
            res = _run_check(root)
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertIn("does not match leaf title 'Alpha Rule'", res.stdout)

    def test_principle_index_ghost_row_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _build_minimal_repo(root)
            cm = root / "skills" / "corn-mode" / "SKILL.md"
            text = cm.read_text(encoding="utf-8").replace(
                "| **Alpha Rule** | `../principle-alpha/SKILL.md` | Follow alpha rule. |",
                "| **Alpha Rule** | `../principle-alpha/SKILL.md` | Follow alpha rule. |\n"
                "| **Ghost Rule** | `../principle-ghost/SKILL.md` | Stale row. |",
            )
            cm.write_text(text, encoding="utf-8", newline="\n")
            res = _run_check(root)
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertIn("unknown principle 'principle-ghost'", res.stdout)

    def test_per_layer_count_drift_fails_across_manifests_and_readmes(self) -> None:
        mutations = [
            ("plugin.json", "1 reusable principles", "9 reusable principles", "plugin.json: description says 9 reusable principles, the repo has 1"),
            (".claude-plugin/marketplace.json", "1 playbooks", "5 playbooks", "description says 5 playbooks, the repo has 1"),
            ("README.md", "1 standalone skills", "4 standalone skills", "README.md: says 4 standalone skills, the repo has 1"),
            ("README.zh-TW.md", "1 \u500b playbook", "3 \u500b playbook", "README.zh-TW.md: says 3 playbooks, the repo has 1"),
        ]
        for rel_path, old, new, expected_msg in mutations:
            with self.subTest(target=rel_path):
                with tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    _build_minimal_repo(root)
                    target = root / rel_path
                    updated = target.read_text(encoding="utf-8").replace(old, new, 1)
                    target.write_text(updated, encoding="utf-8", newline="\n")
                    res = _run_check(root)
                    self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
                    self.assertIn(expected_msg, res.stdout)


if __name__ == "__main__":
    unittest.main()
