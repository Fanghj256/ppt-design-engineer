import re
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from tools.build_release import SKILL, ROOT, package
from tools.check_install import check_install


class PackageTest(unittest.TestCase):
    def test_extracted_release_passes_install_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "安装测试"
            package(dest)
            with ZipFile(dest / "ppt-design-engineer.zip") as archive:
                archive.extractall(dest)
            self.assertEqual(check_install(dest / SKILL.name), [])
            self.assertTrue(any("多套" in msg for msg in check_install(dest)))

    def test_self_contained_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            package(Path(tmp))
            with ZipFile(Path(tmp) / "ppt-design-engineer.zip") as archive:
                files = set(archive.namelist())
                for path in ["LICENSE", "SKILL.md", "assets/deck-stage.js",
                             "assets/deck-editor.js", "references/editor.md",
                             "references/pptx-export.md", "scripts/export_capture.cjs",
                             "scripts/export_pptx.py",
                             "licenses/garden-skills.txt", "licenses/frontend-slides.txt",
                             "scripts/check_pptx.py"]:
                    self.assertIn(f"{SKILL.name}/{path}", files)
                for path in files:
                    self.assertEqual(PurePosixPath(path).parts[0], SKILL.name)
                    if not path.endswith(".md"):
                        continue
                    for link in re.findall(r"\]\(([^)]+)\)", archive.read(path).decode()):
                        if link.startswith(("https://", "http://", "#")):
                            continue
                        target = (ROOT / path).parent / link.split("#")[0]
                        self.assertIn(target.resolve().relative_to(ROOT).as_posix(), files)
            for name in ("01-type", "02-transit"):
                with self.subTest(name=name):
                    html = (Path(tmp) / f"{name}.html").read_text(encoding="utf-8")
                    self.assertIn("Copyright (c) 2025 Zara Zhang", html)
                    self.assertIn("Fanghj256", html)
                    self.assertIn("customElements.define('deck-stage'", html)
                    self.assertNotIn("data-deck-editor", html)
                    self.assertNotRegex(html, r"""(?:src|href)=["'](?!#)|@import|url\((?!#)""")
            self.assertEqual((ROOT / "LICENSE").read_bytes(), (SKILL / "LICENSE").read_bytes())
