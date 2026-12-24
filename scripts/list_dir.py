#!/usr/bin/env python3
"""Read-only directory listing for project-master path picking."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SKIP_NAMES = {".git"}


def list_entries(root: Path) -> dict:
    if not root.exists():
        raise SystemExit(f"路径不存在：{root}")
    if not root.is_dir():
        raise SystemExit(f"不是目录：{root}")
    dirs = []
    files = []
    try:
        children = sorted(root.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
    except OSError as exc:
        raise SystemExit(f"无法列出目录：{exc}") from exc
    for child in children:
        if child.name in SKIP_NAMES:
            continue
        item = {
            "name": child.name,
            "path": str(child.resolve()),
            "kind": "dir" if child.is_dir() else "file",
        }
        if child.is_dir():
            dirs.append(item)
        else:
            files.append(item)
    parent = root.resolve().parent
    return {
        "current": str(root.resolve()),
        "parent": str(parent) if parent != root.resolve() else "",
        "dirs": dirs,
        "files": files,
        "actions": ["进入更深一级", "开始"],
        "read_only": True,
    }


def render(report: dict) -> str:
    lines = [
        "# 当前目录选项",
        "",
        f"当前：{report['current']}",
        "",
        "## 目录",
        "",
    ]
    if report["dirs"]:
        for i, item in enumerate(report["dirs"], 1):
            lines.append(f"{i}. [目录] {item['name']}")
    else:
        lines.append("无")
    lines += ["", "## 文件", ""]
    if report["files"]:
        start = len(report["dirs"]) + 1
        for i, item in enumerate(report["files"], start):
            lines.append(f"{i}. [文件] {item['name']}")
    else:
        lines.append("无")
    lines += [
        "",
        "## 可选动作",
        "",
        "- 选一个目录：进入该目录，再列出下一层选项",
        "- 选一个文件：把该文件记入待检查范围，仍留在当前目录",
        "- 开始：停止挑选，按已选范围执行当前模式",
        "",
        "本次只列出目录，没有改任何文件。",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="只读列出当前目录的全部选项")
    parser.add_argument("path", nargs="?", default=".", help="要列出的目录，默认当前目录")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = list_entries(Path(args.path))
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(render(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
