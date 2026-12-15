"""Opt-in integration tests. Set PPTX_EXPORT_CHANNEL=chrome or msedge."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/ppt-design-engineer"
SCRIPT = SKILL / "scripts/export_pptx.py"
FIXTURE = ROOT / "tests/fixtures/export/index.html"
CHANNEL = os.getenv("PPTX_EXPORT_CHANNEL")


@unittest.skipUnless(CHANNEL, "Set PPTX_EXPORT_CHANNEL to enable the optional browser exporter")
class TestExport(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "result"

    def export(self, *args, path=FIXTURE, error=None):
        proc = subprocess.run([sys.executable, str(SCRIPT), str(path), "--channel", CHANNEL,
                               "--out", str(self.out), *args], capture_output=True)
        info = proc.stderr.decode(errors="replace")
        if error:
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn(error, info)
            self.assertFalse(self.out.exists())
            return
        self.assertEqual(proc.returncode, 0, info)
        inventory = subprocess.check_output([sys.executable, str(SCRIPT.with_name("check_pptx.py")),
                                             str(self.out / "deck.pptx")])
        pages = json.loads((self.out / "report.json").read_text(encoding="utf-8"))["pages"]
        return pages, json.loads(inventory)["slides"]

    def modified(self, old, new):
        html = FIXTURE.read_text(encoding="utf-8")
        self.assertIn(old, html)
        html = html.replace(old, new).replace("../../../.agents/skills/ppt-design-engineer",
                                             SKILL.as_uri())
        path = self.root / "test.html"
        path.write_text(html, encoding="utf-8")
        return path

    def test_final(self):
        from PIL import Image
        pages, slides = self.export()
        self.assertEqual([(p["id"], p["step"]) for p in pages], [("proof", 1)])
        self.assertEqual([o["name"] for o in pages[0]["fallback"]], ["print"])
        self.assertEqual(slides[0]["pictures"], 2)
        self.assertEqual(slides[0]["tables"], 1)
        with ZipFile(self.out / "deck.pptx") as package:
            xml = ET.fromstring(package.read("ppt/slides/slide1.xml"))
            values = [t.text for t in xml.findall(".//{*}t")]
            for expected in ("三色印样", "右上方是三块色样，", "深蓝", "#FFB54F"):
                self.assertEqual(values.count(expected), 1)
            self.assertTrue(xml.findall(".//{*}ea"))
            self.assertIn((self.out / "1-base.png").read_bytes(),
                          [package.read(n) for n in package.namelist() if n.startswith("ppt/media/")])
        with Image.open(self.out / "1-base.png") as base:
            # All editable objects are absent from the static layer; gradient remains.
            self.assertEqual(len(base.crop((0, 0, 1090, 1080)).getcolors()), 1)
            self.assertEqual(len(base.crop((1090, 0, 1920, 460)).getcolors()), 1)
            self.assertIsNone(base.crop((1100, 490, 1790, 890)).getcolors())

    def test_steps(self):
        pages, slides = self.export("--mode", "steps")
        self.assertEqual([p["step"] for p in pages], [0, 1])
        self.assertEqual([s["tables"] for s in slides], [0, 1])
        self.assertEqual(pages[0]["hidden"], ["values"])

    def test_typography(self):
        pages, slides = self.export("--mode", "steps", "--text-selector",
                                    "h1,h2,p,.kicker,.proof span", path=ROOT / "examples/01-type/index.html")
        self.assertEqual([p["step"] for p in pages], [0, 0, 1, 2, 0])
        self.assertEqual([s["text_shapes"] for s in slides], [6, 8, 8, 8, 3])
        self.assertEqual([s["pictures"] for s in slides], [1] * 5)

    def test_export_after_browser_edit_and_reorder(self):
        subprocess.run(["node", str(ROOT / "tests/editor-to-pptx.cjs"), CHANNEL, str(self.root)],
                       check=True, timeout=45)
        path = self.root / "rain.show.html"
        self.assertNotIn("讲者提示", path.read_text(encoding="utf-8"))
        pages, slides = self.export("--mode", "steps", path=path)
        self.assertEqual([p["id"] for p in pages], ["yard"] * 3 + ["gate", "garden"])
        self.assertEqual([s["text_shapes"] for s in slides], [1, 2, 3, 2, 2])
        with ZipFile(self.out / "deck.pptx") as package:
            for i in (1, 2, 3):
                slide = ET.fromstring(package.read(f"ppt/slides/slide{i}.xml"))
                self.assertEqual(slide.find(".//{*}t").text, "雨后的操场")

    def test_no_silent_fallback(self):
        path = self.modified("<h1 ", '<h1 style="transform: rotate(2deg)" ')
        self.export(path=path, error="--allow-static")
        pages, slides = self.export("--allow-static", path=path)
        self.assertEqual(pages[0]["warnings"][0]["requested"], "text")
        self.assertEqual(slides[0]["text_shapes"], 2)

    def test_nested(self):
        self.export(path=self.modified("三色印样</h1>", '<b data-pptx="text">三色印样</b></h1>'),
                    error="Nested marks")

    def test_unmarked(self):
        path = self.modified('data-pptx="text"', "")
        pages, slides = self.export(path=path)
        self.assertEqual(slides[0]["text_shapes"], 0)
        self.assertIn("unmarked h1", [item["reason"] for item in pages[0]["fallback"]])

    def test_image_only_requires_opt_in(self):
        path = self.modified("data-pptx=", "data-skip=")
        self.export(path=path, error="image-only page")

    def test_missing_image(self):
        self.export(path=self.modified("data:image/png;base64,", "missing.png#"), error="decode")


if __name__ == "__main__":
    unittest.main()
