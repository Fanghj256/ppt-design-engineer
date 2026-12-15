import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.check_install import check_install


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / ".agents/skills/ppt-design-engineer"
SCRIPT = ROOT / "tools/check_install.py"


class InstallTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name) / "试用 sample"
        self.skill = shutil.copytree(SOURCE, self.base / SOURCE.name)
        self.entry = self.skill / "SKILL.md"

    def report(self):
        return "\n".join(check_install(self.skill))

    def test_cli_requires_path_and_does_not_change_files(self):
        def run(*args):
            return subprocess.run([sys.executable, "-B", SCRIPT, *args],
                                  cwd=self.skill, capture_output=True).returncode

        def snapshot():
            return {p: p.read_bytes() for p in self.base.rglob("*") if p.is_file()}

        before = snapshot()
        self.assertEqual(run(), 2)
        self.assertEqual(run("."), 0)
        self.assertEqual(run(self.entry), 1)
        self.assertEqual(run(self.base / "missing"), 1)
        self.assertEqual(snapshot(), before)

    def test_wrong_layer(self):
        nested = self.skill / SOURCE.name
        nested.mkdir()
        self.entry.rename(nested / "SKILL.md")
        self.assertIn("多套", self.report())
        self.assertIn("缺少 SKILL.md", self.report())

    def test_missing_and_empty(self):
        (self.skill / "scripts/check_pptx.py").unlink()
        (self.skill / "assets/deck-stage.js").write_bytes(b"")
        (self.skill / "LICENSE").unlink()
        report = self.report()
        for path in ("scripts/check_pptx.py", "assets/deck-stage.js", "LICENSE"):
            self.assertIn(path, report)

    def test_invalid_entry(self):
        self.entry.write_text("---\nname: example\n---\ntext", encoding="utf-8")
        self.assertIn("description", self.report())
        self.entry.write_bytes(b"\xff")
        self.assertIn("UTF-8", self.report())

    def test_markdown_cycle_external_links_and_missing_image(self):
        extra = self.skill / "references/试 用.md"
        with self.entry.open("a", encoding="utf-8") as stream:
            stream.write("\n[试](references/试%20用.md#标题)")
        extra.write_text('[a](../SKILL.md) [b](#top) [c](https://example.org)',
                         encoding="utf-8")
        with patch("socket.socket", side_effect=AssertionError("network")):
            self.assertEqual(self.report(), "")
        extra.write_text('![d](../assets/missing.png "sample")', encoding="utf-8")
        self.assertIn("assets/missing.png", self.report())

    def test_reject_escape_before_lookup(self):
        with self.entry.open("a", encoding="utf-8") as stream:
            for path in ("../secret", "%2e%2e%5csecret", "//example.org/secret",
                         "C:/secret", "file:///secret"):
                stream.write(f"\n[x]({path})")
        self.assertEqual(self.report().count("越界"), 5)

    def test_linked_directory(self):
        assets = self.skill / "assets"
        outside = self.base / "outside"
        assets.rename(outside)
        if sys.platform == "win32":
            # A junction needs no Developer Mode or elevated symlink privilege.
            import _winapi
            _winapi.CreateJunction(str(outside), str(assets))
        else:
            assets.symlink_to(outside, target_is_directory=True)
        self.assertIn("符号链接", self.report())
