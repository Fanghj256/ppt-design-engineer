import re
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from tools.build_release import SKILL, ROOT, package


class PackageTest(unittest.TestCase):
    def test_self_contained_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            package(Path(tmp))
            with ZipFile(Path(tmp) / "ppt-design-engineer.zip") as archive:
                files = set(archive.namelist())
                for path in ["LICENSE", "SKILL.md", "assets/deck-stage.js",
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
            html = (Path(tmp) / "01-type.html").read_text(encoding="utf-8")
            self.assertIn("Copyright (c) 2025 Zara Zhang", html)
            self.assertIn("Fanghj256", html)
            self.assertIn("customElements.define('deck-stage'", html)
            self.assertNotRegex(html, r"""(?:src|href)=["'](?!#)|@import|url\((?!#)""")
            self.assertEqual((ROOT / "LICENSE").read_bytes(), (SKILL / "LICENSE").read_bytes())
