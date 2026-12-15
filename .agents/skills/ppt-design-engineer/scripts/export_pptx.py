"""将可信、离线的 deck-stage HTML 导出到新目录，保留显式标记的原生对象。"""
import argparse
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from math import ceil, floor
from pathlib import Path

try:
    import pptx
    from PIL import Image, ImageChops, ImageDraw
    from pptx.dml.color import RGBColor
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.xmlchemy import OxmlElement
    from pptx.util import Pt
except ImportError as error:
    raise SystemExit(f"{error}. Install python-pptx and Pillow in a separate environment.")


def unit(px):
    return Pt(px / 2)


def position(obj):
    return [unit(obj[key]) for key in ("x", "y", "width", "height")]


def write_text(frame, line):
    frame.word_wrap = False
    frame.auto_size = None
    frame.margin_left = unit(line.get("left", 0))
    frame.margin_right = unit(line.get("right", 0))
    frame.margin_top = frame.margin_bottom = 0
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    para = frame.paragraphs[0]
    para.alignment = {"center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT,
                      "end": PP_ALIGN.RIGHT}.get(line.get("align"), PP_ALIGN.LEFT)
    para.space_before = para.space_after = 0
    run = para.add_run()
    run.text = line["text"]
    font = run.font
    font.name = line["font"]
    font.size = unit(line["size"])
    font.bold, font.italic = line["bold"], line["italic"]
    font.color.rgb = RGBColor(*line["color"])
    props = run._r.get_or_add_rPr()
    props.set("lang", "zh-CN")
    props.set("spc", str(round(line["spacing"] * 50)))
    ea = OxmlElement("a:ea")
    ea.set("typeface", font.name)
    props.append(ea)


def make_table(slide, obj):
    rows = obj["rows"]
    shape = slide.shapes.add_table(len(rows), len(rows[0]), *position(obj))
    shape.name = obj["name"]
    table = shape.table
    table.first_row = table.horz_banding = False
    for col, data in zip(table.columns, rows[0]):
        col.width = unit(data["width"])
    for row, cells in zip(table.rows, rows):
        row.height = unit(cells[0]["height"])
        for cell, data in zip(row.cells, cells):
            cell.margin_left, cell.margin_right = unit(data["left"]), unit(data["right"])
            cell.margin_top = cell.margin_bottom = 0
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            write_text(cell.text_frame, dict(data, left=0, right=0))
            props = cell._tc.get_or_add_tcPr()
            for side, edge in zip("LRTB", data["edges"]):
                line = OxmlElement("a:ln" + side)
                if edge:
                    line.set("w", str(unit(edge["width"])))
                    fill = OxmlElement("a:solidFill")
                    rgb = OxmlElement("a:srgbClr")
                    rgb.set("val", str(RGBColor(*edge["color"])))
                    fill.append(rgb)
                    line.append(fill)
                else:
                    line.append(OxmlElement("a:noFill"))
                props.append(line)
            if data["fill"]:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(*data["fill"])
            else:
                cell.fill.background()


def verify_mask(reference, base, page):
    """Reject unchanged objects and unexpected changes outside the masked regions."""
    with Image.open(reference) as before, Image.open(base) as after:
        diff = ImageChops.difference(before.convert("RGB"), after.convert("RGB"))
    outside = diff.copy()
    draw = ImageDraw.Draw(outside)
    for obj in page["native"]:
        for r in obj.get("lines", [obj]):
            box = (floor(r["x"]), floor(r["y"]), ceil(r["x"] + r["width"]),
                   ceil(r["y"] + r["height"]))
            if not diff.crop(box).getbbox():
                raise ValueError(f"Mask had no effect: {obj['name']}")
            pad = ceil(r.get("size", 0) * .25) + 3
            draw.rectangle((box[0]-pad, box[1]-pad, box[2]+pad, box[3]+pad), fill="black")
    if outside.getbbox():
        raise ValueError(f"Unstable page or unexpected mask: {outside.getbbox()}")


def build(args, folder):
    script = Path(__file__).with_name("export_capture.cjs")
    subprocess.run(["node", str(script), str(args.html.resolve()), str(folder), args.channel,
                    args.mode, args.text_selector], check=True, timeout=args.timeout)
    capture = folder / "capture.json"
    report = json.loads(capture.read_text(encoding="utf-8"))
    capture.unlink()
    report["python-pptx"] = pptx.__version__
    report["staticLayer"] = "All other content, including CSS backgrounds and artwork"
    deck = pptx.Presentation()
    deck.slide_width, deck.slide_height = unit(1920), unit(1080)
    props = deck.core_properties
    props.author = props.last_modified_by = "PPT Design Engineer"
    props.created = props.modified = datetime.now(timezone.utc)
    fonts = set()
    for page in report["pages"]:
        number = page["number"]
        base = folder / f"{number}-base.png"
        warnings = [item for item in page["fallback"] if "requested" in item]
        if not page["native"]:
            warnings.append({"reason": "image-only page"})
        page["warnings"] = warnings
        if warnings and not args.allow_static:
            raise ValueError(f"Slide {number}: {warnings}. Review or use --allow-static")
        print(f"Slide {number}: {len(page['native'])} editable, "
              f"{len(page['fallback'])} static, {len(page['hidden'])} hidden", file=sys.stderr)
        for item in warnings:
            print("WARNING:", item, file=sys.stderr)
        verify_mask(folder / f"{number}.png", base, page)
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.shapes.add_picture(str(base), 0, 0, deck.slide_width, deck.slide_height).name = "Static"
        for obj in page["native"]:
            if obj["kind"] == "text":
                for i, line in enumerate(obj["lines"], 1):
                    size = line["size"]
                    mid = line["y"] + line["height"] / 2
                    # Browser Range and Office line boxes have different baselines.
                    # Calibrated at 1920x1080 in PowerPoint 16 and WPS on Windows.
                    if line["font"].startswith(("Source Han Serif", "Noto Serif SC")):
                        mid += size * .085
                    elif line["font"] == "Microsoft YaHei":
                        mid += size * .02
                    box = slide.shapes.add_textbox(unit(line["x"]), unit(mid - size * .65),
                                                   unit(line["width"] + 8), unit(size * 1.3))
                    box.name = f"{obj['name']} {i}"
                    write_text(box.text_frame, line)
                    fonts.add(line["font"])
            elif obj["kind"] == "table":
                make_table(slide, obj)
                fonts.update(c["font"] for row in obj["rows"] for c in row if c["text"])
            elif obj["kind"] == "image":
                source = folder / obj.pop("file")
                with Image.open(source) as im:
                    if im.format not in ("PNG", "JPEG") or getattr(im, "is_animated", False):
                        raise ValueError(f"Expected static PNG/JPEG: {obj['name']}")
                shape = slide.shapes.add_picture(str(source), *position(obj))
                shape.name = obj["name"]
                shape._element.nvPicPr.cNvPr.set("descr", obj["alt"])
                source.unlink()
            else:
                raise ValueError(obj["kind"])
    report["fonts"] = sorted(fonts)
    (folder / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf8")
    deck.save(folder / "deck.pptx")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", type=Path)
    parser.add_argument("--out", required=True, type=Path, help="新目录，包含 deck.pptx、报告与对照图")
    parser.add_argument("--mode", choices=["final", "steps"], default="final")
    parser.add_argument("--channel", choices=["chrome", "msedge", "chromium"], default="chrome")
    parser.add_argument("--text-selector", default="", help="额外选择可编辑文字的 CSS 选择器")
    parser.add_argument("--allow-static", action="store_true", help="允许不支持的样式或整页静态回退")
    parser.add_argument("--timeout", type=int, default=120, help="整次浏览器采集时限（秒）")
    args = parser.parse_args()
    if not args.html.is_file() or args.out.exists() or args.timeout <= 0:
        parser.error("需要本地 HTML 文件、尚不存在的输出目录和正数超时")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
        folder = Path(tmp) / "result"
        folder.mkdir()
        build(args, folder)
        folder.rename(args.out)
    print(args.out / "deck.pptx")


if __name__ == "__main__":
    main()
