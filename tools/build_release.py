"""Package tracked Skill files and self-contained lessons. No network."""
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/ppt-design-engineer"
EXAMPLES = ("01-type", "02-transit")


def package(dest):
    dest.mkdir(parents=True, exist_ok=True)
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z", "--", SKILL.relative_to(ROOT).as_posix()],
        cwd=ROOT).decode().split("\0")
    if not tracked[0]:
        raise ValueError("Build from a Git checkout with staged or committed Skill files")
    with ZipFile(dest / "ppt-design-engineer.zip", "w") as archive:
        for name in sorted(filter(None, tracked)):
            path = ROOT / name
            if path.is_symlink() or not path.is_file():
                raise ValueError(name)
            info = ZipInfo(path.relative_to(SKILL.parent).as_posix())
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)
    script = (SKILL / "assets/deck-stage.js").read_text(encoding="utf-8")
    ref = '<script src="../../.agents/skills/ppt-design-engineer/assets/deck-stage.js"></script>'
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    for name in EXAMPLES:
        html = (ROOT / "examples" / name / "index.html").read_text(encoding="utf-8")
        if html.count(ref) != 1 or "</script" in script.lower():
            raise ValueError(f"Review script embedding for {name}")
        html = html.replace(ref, f"<!--\n{license_text}-->\n<script>\n{script}\n</script>")
        (dest / f"{name}.html").write_bytes(html.encode("utf-8"))


if __name__ == "__main__":
    package(ROOT / "output")
