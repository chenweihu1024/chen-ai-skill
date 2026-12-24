#!/usr/bin/env python3
"""Read-only inventory of folders and files for project-master full read."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

SKIP_DIR_NAMES = {".git"}
TEXT_SUFFIXES = {
    ".md",
    ".txt",
    ".py",
    ".java",
    ".kt",
    ".kts",
    ".swift",
    ".m",
    ".h",
    ".c",
    ".cc",
    ".cpp",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".go",
    ".rs",
    ".rb",
    ".php",
    ".cs",
    ".dart",
    ".xml",
    ".gradle",
    ".json",
    ".yml",
    ".yaml",
    ".toml",
    ".ini",
    ".cfg",
    ".sh",
    ".html",
    ".css",
    ".scss",
    ".sql",
    ".properties",
}
TEXT_NAMES = {
    "Makefile",
    "Dockerfile",
    "Podfile",
    "Gemfile",
    "README",
    "LICENSE",
    "CHANGELOG",
}


def is_probably_text(path: Path) -> bool:
    if path.suffix.lower() in TEXT_SUFFIXES or path.name in TEXT_NAMES:
        return True
    try:
        sample = path.read_bytes()[:2048]
    except OSError:
        return False
    if b"\x00" in sample:
        return False
    return True


def first_lines(path: Path, limit: int = 12) -> list[str]:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped:
            lines.append(stripped[:160])
        if len(lines) >= limit:
            break
    return lines


def inventory(root: Path) -> dict:
    if not root.exists():
        raise SystemExit(f"路径不存在：{root}")
    if root.is_file():
        files = [root]
        base = root.parent
        folders = []
    elif root.is_dir():
        base = root
        files = []
        folders = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIR_NAMES]
            rel_dir = Path(dirpath).relative_to(base)
            folders.append("." if str(rel_dir) == "." else rel_dir.as_posix())
            for name in sorted(filenames):
                files.append(Path(dirpath) / name)
    else:
        raise SystemExit(f"无法读取：{root}")

    folder_rows = []
    for folder in folders:
        folder_rows.append({"path": folder, "kind": "dir"})

    file_rows = []
    for path in files:
        rel = path.name if root.is_file() else path.relative_to(base).as_posix()
        text = is_probably_text(path)
        row = {
            "path": rel,
            "kind": "file",
            "suffix": path.suffix.lower(),
            "bytes": path.stat().st_size if path.exists() else 0,
            "text": text,
            "preview": first_lines(path) if text else [],
        }
        file_rows.append(row)
    return {
        "root": str(root.resolve()),
        "folder_count": len(folder_rows),
        "file_count": len(file_rows),
        "folders": folder_rows,
        "files": file_rows,
        "read_only": True,
    }


def render(report: dict) -> str:
    lines = [
        "# 项目清单",
        "",
        f"路径：{report['root']}",
        f"文件夹：{report['folder_count']}",
        f"文件：{report['file_count']}",
        "",
        "## 文件夹",
        "",
    ]
    if report["folders"]:
        lines.extend(f"- {item['path']}" for item in report["folders"])
    else:
        lines.append("无")
    lines += ["", "## 文件", ""]
    if report["files"]:
        for item in report["files"]:
            kind = "文本" if item["text"] else "非文本"
            preview = " | ".join(item["preview"][:3]) if item["preview"] else ""
            extra = f"；开头：{preview}" if preview else ""
            lines.append(f"- {item['path']}（{kind}，{item['bytes']} 字节{extra}）")
    else:
        lines.append("无")
    lines += ["", "本次只读列出清单。每个文件夹和文件的作用由后续阅读补全，脚本不改文件。"]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="只读列出项目里的文件夹和文件")
    parser.add_argument("path", nargs="?", default=".", help="项目根目录或单个文件")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = inventory(Path(args.path))
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(render(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
