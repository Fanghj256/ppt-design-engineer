"""Package tracked Skill files. No network."""
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/ppt-design-engineer"


def package(dest):
    dest.mkdir(parents=True, exist_ok=True)
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z", "--", SKILL.relative_to(ROOT).as_posix(),
         "templates/registry.json", "templates/skeleton.html", "templates/chassis/*.css",
         "templates/themes/*.css", "tools/compose_deck.py"],
        cwd=ROOT).decode().split("\0")
    if SKILL.relative_to(ROOT).as_posix() + "/SKILL.md" not in tracked:
        raise ValueError("Build from a Git checkout with staged or committed Skill files")
    with ZipFile(dest / "ppt-design-engineer.zip", "w") as archive:
        for name in sorted(filter(None, tracked)):
            path = ROOT / name
            if path.is_symlink() or not path.is_file():
                raise ValueError(name)
            relative = path.relative_to(SKILL) if path.is_relative_to(SKILL) else Path(name)
            info = ZipInfo((Path(SKILL.name) / relative).as_posix())
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)


if __name__ == "__main__":
    package(ROOT / "output")
