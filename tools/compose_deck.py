"""Bundle one offline template. Requires only Python's standard library."""
import argparse
import json
import re
import shutil
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "templates"
SKILL = ROOT if (ROOT / "SKILL.md").is_file() else ROOT / ".agents/skills/ppt-design-engineer"
GALLERY = ROOT / "gallery"


def read(path):
    return path.read_text(encoding="utf-8")


def asset(root, relative):
    # Registry paths are portable URLs as well as local filenames.
    if not re.fullmatch(r"(?:[a-z0-9_-]+/)+[a-z0-9_-]+[.](?:css|jpg)", relative):
        raise ValueError(f"Invalid asset path: {relative}")
    path = root / relative
    for part in (path, *path.parents):
        if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
            raise ValueError(f"Linked asset path: {part}")
        if part == root:
            break
    return path


def validate_registry(data):
    for entry in [*data["chassis"], *data["themes"]]:
        if not re.fullmatch(r"[a-z0-9-]+", entry["id"]):
            raise ValueError("Invalid registry id")
        asset(LIB, entry["css"])
    for theme in data["themes"]:
        asset(GALLERY, theme["preview"])
        if theme["mode"] not in ("light", "dark", "mixed"):
            raise ValueError("Invalid theme mode")
        if not all(re.fullmatch(r"#[0-9a-fA-F]{6}", color) for color in theme["palette"].values()):
            raise ValueError("Invalid palette color")


def registry():
    data = json.loads(read(LIB / "registry.json"))
    validate_registry(data)
    return data


def bundle(data, theme):
    family = next(c for c in data["chassis"] if c["id"] == theme["chassis"])
    return "\n".join(read(asset(LIB, file)) for file in
                     ("chassis/_base.css", family["css"], theme["css"]))


def init(directory, css):
    directory.mkdir(parents=True, exist_ok=True)
    html = read(LIB / "skeleton.html").replace("/* deck.css */", css)
    html = html.replace('data-deck-id="starter"', f'data-deck-id="{uuid4().hex}"')
    license_text = read(SKILL / "licenses/frontend-slides.txt")
    html = html.replace("<!-- LICENSE -->", f"<!--\n{license_text}\n-->")
    # The editor only activates inline, and saved copies must travel alone.
    for name in ("deck-editor.js", "deck-stage.js"):
        source = SKILL / "assets" / name
        shutil.copyfile(source, directory / name)
        html = html.replace(f"/* {name} */", read(source))
    (directory / "deck.css").write_text(css, encoding="utf-8")
    (directory / "index.html").write_text(html, encoding="utf-8")


def main():
    data = registry()
    themes = {t["id"]: t for t in data["themes"]}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--theme", choices=themes)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true")
    group.add_argument("--css-out", type=Path)
    group.add_argument("--init", type=Path)
    args = parser.parse_args()
    if args.list:
        for t in themes.values():
            print(f"{t['code']}  {t['id']:20} {t['chassis']:20} {t['mode']:6} {t['name']}")
        return
    if not args.theme:
        parser.error("--theme is required to compose a deck")
    css = bundle(data, themes[args.theme])
    if args.init:
        if any((args.init / name).exists() for name in
               ("index.html", "deck.css", "deck-stage.js", "deck-editor.js")):
            parser.error("Refusing to overwrite an existing deck")
        init(args.init, css)
    else:
        args.css_out.parent.mkdir(parents=True, exist_ok=True)
        args.css_out.write_text(css, encoding="utf-8")


if __name__ == "__main__":
    main()
