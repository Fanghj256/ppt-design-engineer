"""Read-only checks for one extracted ppt-design-engineer directory."""
import argparse
from collections import deque
from pathlib import Path
import re
import stat
from urllib.parse import unquote


NAME = "ppt-design-engineer"
REQUIRED = (
    "references/template-guide.md", "scripts/validate_deck.cjs",
    "SKILL.md", "LICENSE", "agents/openai.yaml", "assets/deck-stage.js",
    "licenses/frontend-slides.txt", "licenses/garden-skills.txt",
    "scripts/check_pptx.py", "references/3d-workflow.md",
    "references/acceptance.md", "references/design.md", "references/html-stage.md",
    "references/powerpoint.md", "references/present-edit.md",
    "references/visual-resources.md",
)
# Inline Markdown links and images, optionally with a quoted title.
LINK = re.compile(r'\]\(\s*(<[^>\n]+>|[^\s()]+)(?:\s+"[^"\n]*")?\s*\)')


def local_target(source, href):
    if href.lower().startswith(("https://", "http://", "mailto:")):
        return None
    path = unquote(re.split(r"[?#]", href, 1)[0]).replace("\\", "/")
    if not path:
        return None
    if path.startswith("/") or ":" in path or "\0" in path:
        raise ValueError
    parts = source.split("/")[:-1]
    for part in path.split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if not parts:
                raise ValueError
            parts.pop()
        elif part.endswith((" ", ".")):
            raise ValueError
        else:
            parts.append(part)
    return "/".join(parts)


def inspect_path(path):
    """Reject links and Windows junctions before descending into a directory."""
    info = path.lstat()
    if (stat.S_ISLNK(info.st_mode) or
            getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError("不跟随符号链接或重解析点，请用普通文件夹解压")
    return info


def check_install(root):
    errors = []
    if str(root).startswith(("//", "\\\\")):
        return ["请指定本地解压目录，不能使用网络路径"]
    root = Path(root).absolute()
    try:
        if not stat.S_ISDIR(inspect_path(root).st_mode):
            return ["需要解压后的文件夹，请勿传入 ZIP 或单个文件"]
        if root.name != NAME:
            errors.append(f"请选中名为 {NAME} 的技能文件夹")
        try:
            if stat.S_ISDIR(inspect_path(root / NAME).st_mode):
                errors.append(f"可能多套了一层目录，请检查内层 {NAME}/SKILL.md")
        except FileNotFoundError:
            pass
        if not stat.S_ISREG(inspect_path(root / "SKILL.md").st_mode):
            return errors + ["SKILL.md 应为普通文件"]
    except FileNotFoundError:
        return errors + ["指定目录不存在或缺少 SKILL.md，请检查解压位置"]
    except ValueError as exc:
        return errors + [str(exc)]
    except OSError:
        return errors + ["无法访问目录或 SKILL.md，请检查读取权限"]

    # Only inspect expected files and local links reachable from the package.
    pending = deque(REQUIRED)
    seen = set()
    while pending:
        name = pending.popleft()
        if name in seen:
            continue
        seen.add(name)
        path = root
        try:
            for part in name.split("/"):
                path = path / part
                info = inspect_path(path)
            if not stat.S_ISREG(info.st_mode) or not info.st_size:
                errors.append(f"{name} 不是普通文件或内容为空")
                continue
            if not name.lower().endswith(".md"):
                continue
            body = path.read_text(encoding="utf-8-sig")
        except FileNotFoundError:
            errors.append(f"缺少文件或链接目标 {name}")
            continue
        except UnicodeError:
            errors.append(f"{name} 无法按 UTF-8 读取")
            continue
        except ValueError as exc:
            errors.append(f"{name} {exc}")
            continue
        except OSError:
            errors.append(f"无法读取 {name}，请检查目录结构和权限")
            continue
        if name == "SKILL.md":
            header = body.split("\n---\n", 1)
            if (len(header) != 2 or not header[0].startswith("---\n")
                    or f"name: {NAME}" not in header[0].splitlines()
                    or not re.search(r"(?m)^description:[ \t]+\S", header[0])
                    or not header[1].strip()):
                errors.append("请核对 SKILL.md 开头的 name、description 和正文")
        for href in LINK.findall(body):
            try:
                target = local_target(name, href.strip("<>"))
            except ValueError:
                errors.append(f"{name} 有越界或不支持的路径 {href!r}")
                continue
            if target is not None:
                pending.append(target)
    return errors


def main():
    parser = argparse.ArgumentParser(description="只读检查解压后的 PPT Design Engineer")
    parser.add_argument("directory", help="直接包含 SKILL.md 的 ppt-design-engineer 文件夹")
    errors = check_install(parser.parse_args().directory)
    if errors:
        for error in errors:
            print(f"- {error}")
        return 1
    print("目录检查通过。请在宿主中另行确认技能已加载。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
