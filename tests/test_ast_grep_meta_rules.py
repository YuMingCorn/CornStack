"""Zero-mock verification tests for YAML Meta-Rules documented in skills/ast-grep-guard."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
META_RULES_DOC = REPO_ROOT / "skills" / "ast-grep-guard" / "references" / "meta-rules-and-ast.md"
YAML_FENCE_RE = re.compile(r"```yaml\s*\n(.*?)\n```", re.DOTALL)


def _extract_meta_rules() -> dict[str, str]:
    text = META_RULES_DOC.read_text(encoding="utf-8")
    rules: dict[str, str] = {}
    for m in YAML_FENCE_RE.finditer(text):
        block = m.group(1)
        id_match = re.search(r"(?m)^id:\s*([a-z0-9-]+)\s*$", block)
        if id_match and id_match.group(1).startswith("meta-rule-"):
            rules[id_match.group(1)] = block.strip() + "\n"
    return rules


def _find_ast_grep() -> str | None:
    for candidate in ("ast-grep", "sg"):
        found = shutil.which(candidate)
        if not found:
            continue
        try:
            proc = subprocess.run(
                [found, "--version"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=10,
            )
        except OSError:
            continue
        out = (proc.stdout + proc.stderr).lower()
        if proc.returncode == 0 and "ast-grep" in out:
            return found
    return None


class TestAstGrepMetaRules(unittest.TestCase):
    def test_documented_meta_rules_preserve_structural_invariants(self) -> None:
        rules = _extract_meta_rules()
        expected_ids = ("meta-rule-message-provenance", "meta-rule-ignores-reason")
        for rid in expected_ids:
            self.assertIn(rid, rules, f"Missing documented YAML Meta-Rule '{rid}' in {META_RULES_DOC}")
            body = rules[rid]
            self.assertRegex(body, r"(?m)^language:\s*yaml\s*$")
            self.assertRegex(body, r"(?m)^severity:\s*error\s*$")
            self.assertIn('"rules/**/*.yml"', body)
            self.assertIn('"rules/**/*.yaml"', body)
            self.assertNotIn("./rules/", body)

    def test_meta_rules_pass_live_ast_grep_test_when_cli_available(self) -> None:
        cli = _find_ast_grep()
        require_cli = bool(os.environ.get("CI") or os.environ.get("REQUIRE_AST_GREP"))
        if cli is None:
            if require_cli:
                self.fail("ast-grep CLI is required in CI / REQUIRE_AST_GREP mode but was not found on PATH.")
            self.skipTest("SKIPPED: ast-grep not installed")

        rules = _extract_meta_rules()
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "rules" / "meta").mkdir(parents=True)
            (root / "rule-tests").mkdir(parents=True)
            (root / "sgconfig.yml").write_text(
                "ruleDirs:\n  - rules\ntestConfigs:\n  - testDir: rule-tests\n",
                encoding="utf-8",
                newline="\n",
            )
            for rid, body in rules.items():
                (root / "rules" / "meta" / f"{rid}.yml").write_text(body, encoding="utf-8", newline="\n")

            (root / "rule-tests" / "meta-rules-test.yml").write_text(
                "id: meta-rule-message-provenance\n"
                "valid:\n"
                "  - |\n"
                "    id: demo-rule\n"
                "    message: \"Avoid raw SQL concatenation [#123]\"\n"
                "  - |\n"
                "    id: demo-rule-2\n"
                "    message: \"Block deprecated client call [a1b2c3d]\"\n"
                "invalid:\n"
                "  - |\n"
                "    id: bad-rule\n"
                "    message: \"Do not use this function\"\n"
                "---\n"
                "id: meta-rule-ignores-reason\n"
                "valid:\n"
                "  - |\n"
                "    id: no-ignores-rule\n"
                "    language: python\n"
                "  - |\n"
                "    id: one-ignore\n"
                "    ignores:\n"
                "      - src/legacy.py # Reason: legacy migration tracked in #101\n"
                "  - |\n"
                "    id: two-ignores\n"
                "    ignores:\n"
                "      - src/a.py # Reason: tracked in #101\n"
                "      - src/b.py # Reason: tracked in #102\n"
                "invalid:\n"
                "  - |\n"
                "    id: bare-ignore\n"
                "    ignores:\n"
                "      - src/legacy.py\n"
                "  - |\n"
                "    id: todo-ignore\n"
                "    ignores:\n"
                "      - src/legacy.py # TODO fix later\n"
                "  - |\n"
                "    id: second-missing-reason\n"
                "    ignores:\n"
                "      - src/a.py # Reason: tracked in #101\n"
                "      - src/b.py\n",
                encoding="utf-8",
                newline="\n",
            )

            proc = subprocess.run(
                [cli, "test", "--skip-snapshot-tests"],
                cwd=root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=30,
            )
            self.assertEqual(proc.returncode, 0, f"ast-grep test failed:\n{proc.stdout}\n{proc.stderr}")


if __name__ == "__main__":
    unittest.main()
