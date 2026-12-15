"""Rebuild the paired PPTX example from the local, trusted typography lesson."""
import argparse
import json
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt


def text_layer(slide, run):
    # The 1920px stage maps to a standard 960pt widescreen slide.
    size = run["size"]
    mid = run["y"] + run["height"] / 2
    box = slide.shapes.add_textbox(
        Pt(run["x"] / 2), Pt((mid - size * .65) / 2),
        Pt((run["width"] + 8) / 2), Pt(size * .65))
    box.name = run["text"]
    frame = box.text_frame
    frame.word_wrap = False
    frame.auto_size = None
    frame.margin_left = frame.margin_right = Pt(0)
    frame.margin_top = frame.margin_bottom = Pt(0)
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    para = frame.paragraphs[0]
    para.space_before = para.space_after = Pt(0)
    span = para.add_run()
    span.text = run["text"]
    font = span.font
    font.name = "Source Han Serif SC Heavy" if run["serif"] else "Microsoft YaHei"
    font.bold = run["bold"] and not run["serif"]
    font.size = Pt(size / 2)
    font.color.rgb = RGBColor(*run["color"])
    props = span._r.get_or_add_rPr()
    props.set("lang", "zh-CN")
    props.set("spc", str(round(run["spacing"] * 50)))
    ea = OxmlElement("a:ea")
    ea.set("typeface", font.name)
    props.append(ea)


def build(channel, destination):
    deck = Presentation()
    deck.slide_width, deck.slide_height = Pt(960), Pt(540)
    deck.core_properties.author = "PPT Design Engineer"
    deck.core_properties.last_modified_by = deck.core_properties.author
    deck.core_properties.created = deck.core_properties.modified = datetime.now(timezone.utc)
    deck.core_properties.title = "先读哪一行？"
    with tempfile.TemporaryDirectory() as temp:
        script = Path(__file__).resolve().with_name("capture.cjs")
        subprocess.run(["node", str(script), temp, channel], check=True)
        pages = json.loads((Path(temp) / "text.json").read_text(encoding="utf-8"))
        for index, runs in enumerate(pages):
            slide = deck.slides.add_slide(deck.slide_layouts[6])
            art = str(Path(temp) / f"{index}.png")
            slide.shapes.add_picture(art, 0, 0, deck.slide_width, deck.slide_height)
            for run in runs:
                text_layer(slide, run)
    destination.parent.mkdir(parents=True, exist_ok=True)
    deck.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", default="chrome", choices=["chrome", "msedge", "chromium"])
    parser.add_argument("--out", type=Path, default=Path("output/01-type.pptx"))
    args = parser.parse_args()
    build(args.channel, args.out)
