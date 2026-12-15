"""Build minimal XML fixtures in memory and exercise the CLI as shipped."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

CLI = Path(__file__).resolve().parents[1] / ".agents/skills/ppt-design-engineer/scripts/check_pptx.py"
NS = 'xmlns:p="urn:p" xmlns:a="urn:a" xmlns:r="urn:test/relationships"'
TEXT = "<p:sp><p:txBody><a:p><a:r><a:t>标题</a:t></a:r></a:p></p:txBody></p:sp>"


def fixture(*pages):
    # Use reversed part numbers to distinguish display order from filenames.
    ids, links = [], []
    files = {
        "[Content_Types].xml": "<Types/>",
        "_rels/.rels": '<Relationships><Relationship Id="r1" Target="/ppt/presentation.xml"/></Relationships>',
    }
    for i, page in zip(range(len(pages), 0, -1), pages):
        ids.append(f'<p:sldId id="{256+i}" r:id="r{i}"/>')
        links.append(f'<Relationship Id="r{i}" Target="slides/slide{i}.xml"/>')
        files[f"ppt/slides/slide{i}.xml"] = (
            f"<p:sld {NS}><p:cSld><p:spTree>{page}</p:spTree></p:cSld></p:sld>"
        )
    files["ppt/presentation.xml"] = (
        f'<p:presentation {NS}><p:sldIdLst>{"".join(ids)}</p:sldIdLst></p:presentation>'
    )
    files["ppt/_rels/presentation.xml.rels"] = f'<Relationships>{"".join(links)}</Relationships>'
    return files


class CheckPptxTest(unittest.TestCase):
    def check(self, files, expected):
        with TemporaryDirectory() as folder:
            deck = Path(folder) / "sample.pptx"
            if isinstance(files, bytes):
                deck.write_bytes(files)
            else:
                with ZipFile(deck, "w") as package:
                    for name, content in files.items():
                        package.writestr(name, content)
            run = subprocess.run([sys.executable, str(CLI), str(deck)], capture_output=True)
            self.assertEqual(run.returncode, expected, (run.stdout, run.stderr))
            report = json.loads(run.stdout)
            self.assertEqual(bool(report["errors"]), expected == 2)
            return report["slides"]

    def test_objects_in_display_order(self):
        pages = fixture(f"<p:grpSp>{TEXT}</p:grpSp>", "<p:graphicFrame><a:tbl/></p:graphicFrame>")
        first, second = self.check(pages, 0)
        self.assertEqual(first["text_shapes"], 1)
        self.assertEqual(second["tables"], 1)

    def test_review_warnings(self):
        pages = fixture("", "<p:grpSp><p:pic/></p:grpSp>", "<p:sp/>")
        self.assertEqual([s["warning"] for s in self.check(pages, 1)],
                         ["empty", "image-only", "no-native-text-table-chart"])

    def test_internal_media_and_external_links(self):
        files = fixture(TEXT + '<p:pic><a:blip r:embed="pic"/></p:pic>')
        self.check(files, 2)
        files["ppt/slides/_rels/slide1.xml.rels"] = (
            '<Relationships><Relationship Id="pic" Target="../media/a.png"/>'
            '<Relationship Id="web" TargetMode="External" Target="https://example.org"/>'
            '</Relationships>'
        )
        self.check(files, 2)
        files["ppt/media/a.png"] = b"placeholder"
        self.check(files, 0)

    def test_missing_slide_and_bad_files(self):
        files = fixture(TEXT)
        files["_rels/.rels"] = "<Relationships/>"
        self.check(files, 2)
        files = fixture(TEXT)
        del files["ppt/slides/slide1.xml"]
        self.check(files, 2)
        self.check(fixture(), 2)
        self.check(fixture("<bad>"), 2)
        self.check(b"not a zip", 2)


if __name__ == "__main__":
    unittest.main()
