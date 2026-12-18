"""Tests for check_plugin_text.py. Run: python3 -m unittest discover -s scripts -p 'test_*.py'"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_plugin_text as cpt  # noqa: E402

ALLOWED = {"https://docs.paubox.com/sdks.md", "https://mcp.paubox.com/mcp"}


def reasons(text, rel="skills/paubox/references/x.md"):
    return [why for _, _, why in cpt.check_text(rel, text, ALLOWED)]


class RuleTests(unittest.TestCase):
    def assertFlags(self, text, fragment):
        found = reasons(text)
        self.assertTrue(any(fragment in r for r in found), f"{text!r} not flagged for {fragment!r}: {found}")

    def assertClean(self, text):
        self.assertEqual(reasons(text), [], text)

    def test_refused_wording(self):
        self.assertFlags("Install the SDK first.", '"install"')
        self.assertFlags("After installation, send a test.", '"install"')
        self.assertFlags("Run npm to add it.", "package manager")
        self.assertFlags("Use curl to call the API.", "download command")
        self.assertFlags("Add @paubox/mcp to your config.", "package name")
        self.assertFlags('const p = require("paubox-node");', "require()")
        self.assertFlags('import Paubox from "paubox";', "non-builtin")
        self.assertFlags("const key = process.env.PAUBOX_KEY;", "env var")
        self.assertFlags("Put the key in .env.", ".env file")
        self.assertFlags('"$schema": "x"', "$schema")
        self.assertFlags("Authorization: Bearer $PAUBOX_API_KEY", "shell variable")
        self.assertFlags("Pass --api-key to the CLI.", "flag")
        self.assertFlags("Run `paubox send` to try it.", "CLI command")
        self.assertFlags("```bash", "shell code block")
        self.assertFlags("Edit ~/.config/paubox.json", "config path")

    def test_text_that_passed_in_v044(self):
        self.assertClean('import crypto from "node:crypto";')
        self.assertClean("POST /v1/email/messages")
        self.assertClean("The Paubox CLI can send a test message; see https://docs.paubox.com/sdks.md.")
        self.assertClean("---")
        self.assertClean("Costs $5 per month.")

    def test_urls(self):
        self.assertClean("Connect to https://mcp.paubox.com/mcp`.")
        self.assertFlags("See https://example.com/page", "not in scripts/plugin-url-allowlist.txt")

    def test_normalize_url(self):
        self.assertEqual(cpt.normalize_url("https://a.com/x?id=<id"), "https://a.com/x")
        self.assertEqual(cpt.normalize_url("https://a.com/x/."), "https://a.com/x")

    def test_frontmatter_keys(self):
        good = '---\nname: x\ndescription: "y"\nlicense: Apache-2.0\nmetadata:\n  version: "1"\n---\nbody\n'
        self.assertEqual(reasons(good, "skills/x/SKILL.md"), [])
        bad = '---\nname: x\ndescription: "y"\nallowed-tools: Bash\n---\nbody\n'
        self.assertTrue(any("allowed-tools" in r for r in reasons(bad, "skills/x/SKILL.md")))


class PluginFolderTests(unittest.TestCase):
    def test_rejects_unaccepted_files_and_passes_clean_folder(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "skills/x/references").mkdir(parents=True)
            (root / "skills/x/SKILL.md").write_text('---\nname: x\ndescription: "y"\n---\nHello.\n')
            (root / "skills/x/references/a.md").write_text("Plain text.\n")
            (root / "README.md").write_text("Paubox plugin.\n")
            self.assertEqual(cpt.check_plugin(root, ALLOWED), [])

            (root / "skills/x/run.sh").write_text("echo hi\n")
            (root / "AGENTS.md").write_text("notes\n")
            flagged = {rel for rel, _, _ in cpt.check_plugin(root, ALLOWED)}
            self.assertEqual(flagged, {"skills/x/run.sh", "AGENTS.md"})

    def test_repo_allowlist_loads_and_current_plugin_passes(self):
        allowed = cpt.load_allowlist()
        self.assertIn("https://mcp.paubox.com/mcp", allowed)
        self.assertEqual(cpt.check_plugin(cpt.DEFAULT_PLUGIN, allowed), [])


if __name__ == "__main__":
    unittest.main()
