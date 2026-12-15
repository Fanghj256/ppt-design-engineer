"""Inspect slide objects and basic OPC references without opening PowerPoint."""

import argparse
import json
import posixpath as path
from urllib.parse import unquote
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile


def relationships(package, parts, errors):
    """Index relations by owning XML part. Never fetch external resources."""
    index = {}
    for name in sorted(parts):
        if not name.endswith(".rels"):
            continue
        owner = path.join(path.dirname(path.dirname(name)), path.basename(name)[:-5])
        refs = index[owner] = {}
        for rel in ET.fromstring(package.read(name)).findall("{*}Relationship"):
            rid, target = rel.get("Id"), rel.get("Target", "")
            if not rid or rid in refs or not target:
                errors.append(f"{name}: invalid or duplicate relationship {rid}")
                continue
            if rel.get("TargetMode") == "External":
                refs[rid] = None
                continue
            target = target.split("#", 1)[0]
            part = path.normpath(path.join(path.dirname(owner), target)).lstrip("/") if target else owner
            if part not in parts:
                part = unquote(part)
            if part not in parts:
                errors.append(f"{name}: {rid} missing target {part}")
            refs[rid] = part
    return index


def inventory(slide):
    """Count slide-local objects, including objects in groups."""
    tree = slide.find("{*}cSld/{*}spTree")
    if tree is None:
        raise ValueError("missing slide shape tree")
    shapes = tree.findall(".//{*}sp")
    text_shapes = sum(
        any((t.text or "").strip() for t in shape.findall("{*}txBody//{*}t"))
        for shape in shapes
    )
    counts = {
        "text_shapes": text_shapes,
        "shapes": len(shapes),
        "connectors": len(tree.findall(".//{*}cxnSp")),
        "pictures": len(tree.findall(".//{*}pic")),
        "tables": len(tree.findall(".//{*}tbl")),
        "charts": len(tree.findall(".//{*}chart")),
        "frames": len(tree.findall(".//{*}graphicFrame")),
    }
    if not any(counts.values()) and tree.find(".//{*}contentPart") is None:
        warning = "empty"
    elif counts["pictures"] and not (counts["shapes"] or counts["connectors"] or counts["frames"]):
        warning = "image-only"
    elif not (text_shapes or counts["tables"] or counts["charts"]):
        warning = "no-native-text-table-chart"
    else:
        warning = None
    return dict(counts, warning=warning)


def inspect_deck(package, report):
    errors = report["errors"]
    parts = set(package.namelist())
    ET.fromstring(package.read("[Content_Types].xml"))
    refs = relationships(package, parts, errors)
    presentation = "ppt/presentation.xml"
    if presentation not in refs.get("", {}).values():
        errors.append(f"missing root relationship to {presentation}")
    entries = ET.fromstring(package.read(presentation)).findall("{*}sldIdLst/{*}sldId")
    if not entries:
        errors.append("no slides in presentation")
    for number, entry in enumerate(entries, 1):
        rid = next((v for k, v in entry.items() if k.endswith("}id")), None)
        part = refs.get(presentation, {}).get(rid)
        if not part or part not in parts:
            errors.append(f"slide {number}: unresolved {rid}")
            continue
        slide = ET.fromstring(package.read(part))
        if slide.tag.split("}")[-1] != "sld":
            errors.append(f"slide {number}: {part} is not a slide")
            continue
        for element in slide.iter():
            for attr, value in element.items():
                if "/relationships}" in attr and value and value not in refs.get(part, {}):
                    errors.append(f"{part}: undefined relationship {value}")
        report["slides"].append(dict(number=number, part=part, **inventory(slide)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx")
    args = parser.parse_args()
    report = {"slides": [], "errors": []}
    try:
        with ZipFile(args.pptx) as package:
            inspect_deck(package, report)
    except (OSError, BadZipFile, KeyError, ET.ParseError, RuntimeError, ValueError) as exc:
        report["errors"].append(str(exc))
    print(json.dumps(report, indent=2))
    if report["errors"]:
        return 2
    return int(any(slide["warning"] for slide in report["slides"]))


if __name__ == "__main__":
    raise SystemExit(main())
