#!/usr/bin/env python3
"""Read-only listing of functions touched by uncommitted changes."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

SKIP_SUFFIXES = {
    ".md",
    ".txt",
    ".json",
    ".yml",
    ".yaml",
    ".xml",
    ".gradle",
    ".kts",
    ".css",
    ".scss",
    ".html",
    ".png",
    ".jpg",
    ".svg",
    ".lock",
}
PY_DEF = re.compile(r"^\s*(?:async\s+)?def\s+([A-Za-z_][\w]*)\s*\(")
KT_FUN = re.compile(r"^\s*(?:public|private|protected|internal|override|suspend|actual|expect|\s)*fun\s+([A-Za-z_][\w]*)\s*\(")
JAVA_METHOD = re.compile(
    r"^\s*(?:public|private|protected|static|final|synchronized|native|abstract|default|\s)+[\w.<>,\[\]?]+\s+([A-Za-z_][\w]*)\s*\([^;]*\)\s*(?:throws [\w.,\s]+)?\s*\{?\s*$"
)
JS_FUNC = re.compile(r"^\s*(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_][\w]*)\s*\(")
JS_ASSIGN = re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_][\w]*)\s*=\s*(?:async\s*)?\(")
GO_FUNC = re.compile(r"^\s*func\s+(?:\([^)]+\)\s*)?([A-Za-z_][\w]*)\s*\(")
SKIP_NAMES = {"if", "for", "while", "switch", "catch", "return", "raise", "elif"}


def patterns_for(path: str):
    suffix = Path(path).suffix.lower()
    if suffix == ".py":
        return [PY_DEF]
    if suffix == ".kt":
        return [KT_FUN]
    if suffix == ".java":
        return [JAVA_METHOD]
    if suffix in {".js", ".jsx", ".ts", ".tsx"}:
        return [JS_FUNC, JS_ASSIGN]
    if suffix == ".go":
        return [GO_FUNC]
    return [PY_DEF, KT_FUN, JAVA_METHOD, JS_FUNC, GO_FUNC]


def run_git(repo: Path, args: list[str]) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "git 命令失败")
    return result.stdout


def skip_file(path: str) -> bool:
    suffix = Path(path).suffix.lower()
    return suffix in SKIP_SUFFIXES or Path(path).name.endswith(".min.js")


def functions_in_text(text: str, path: str = "") -> list[str]:
    found = []
    for line in text.splitlines():
        for pattern in patterns_for(path):
            match = pattern.search(line)
            if match:
                name = match.group(1)
                if name not in SKIP_NAMES:
                    found.append(name)
                break
    return found


def parse_diff(diff: str) -> dict[str, dict]:
    files: dict[str, dict] = {}
    current = None
    hunk_lines: list[str] = []

    def flush():
        if current is None:
            return
        names = functions_in_text("\n".join(hunk_lines), current or "")
        entry = files.setdefault(current, {"functions": [], "comment_only": True, "skipped": skip_file(current)})
        for name in names:
            if name not in entry["functions"]:
                entry["functions"].append(name)
        if any(line.startswith("+") or line.startswith("-") for line in hunk_lines):
            body_changed = False
            for line in hunk_lines:
                if not (line.startswith("+") or line.startswith("-")):
                    continue
                payload = line[1:].strip()
                if payload and not payload.startswith("//") and not payload.startswith("#") and not payload.startswith("*") and not payload.startswith("/*"):
                    body_changed = True
                    break
            if body_changed:
                entry["comment_only"] = False

    for line in diff.splitlines():
        if line.startswith("diff --git "):
            flush()
            hunk_lines = []
            current = None
            continue
        if line.startswith("+++ "):
            path = line[4:]
            if path.startswith("b/"):
                path = path[2:]
            current = path if path != "/dev/null" else current
            continue
        if line.startswith("--- "):
            path = line[4:]
            if path.startswith("a/") and current is None:
                current = path[2:]
            continue
        if current is not None:
            hunk_lines.append(line)
    flush()
    return files


def untracked(repo: Path) -> list[str]:
    raw = run_git(repo, ["ls-files", "--others", "--exclude-standard"])
    return [line.strip() for line in raw.splitlines() if line.strip()]


def main() -> int:
    parser = argparse.ArgumentParser(description="列出未提交改动里碰到的函数")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    repo = Path(args.repo)
    try:
        inside = run_git(repo, ["rev-parse", "--is-inside-work-tree"]).strip()
        if inside != "true":
            raise RuntimeError("不是 git 仓库")
        diff = run_git(repo, ["diff", "HEAD"])
        files = parse_diff(diff)
        skipped = []
        changed = []
        for path, info in files.items():
            if info["skipped"]:
                skipped.append(path)
                continue
            changed.append(
                {
                    "path": path,
                    "functions": info["functions"],
                    "comment_only": info["comment_only"] and not info["functions"],
                    "source": "diff",
                }
            )
        for path in untracked(repo):
            if skip_file(path):
                skipped.append(path)
                continue
            full = repo / path
            text = full.read_text(encoding="utf-8", errors="replace") if full.is_file() else ""
            changed.append(
                {
                    "path": path,
                    "functions": functions_in_text(text, path),
                    "comment_only": False,
                    "source": "untracked",
                }
            )
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    report = {
        "repo": str(repo.resolve()),
        "changed": changed,
        "skipped": skipped,
        "empty": not changed and not skipped,
        "read_only": True,
    }
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    if report["empty"]:
        print("没有未提交改动")
        return 0
    print("# 未提交函数")
    print()
    if not changed:
        print("没有函数改动")
    for item in changed:
        names = "、".join(item["functions"]) if item["functions"] else "未识别到函数名"
        extra = "；看起来只改了注释" if item["comment_only"] else ""
        print(f"- {item['path']}（{item['source']}）：{names}{extra}")
    print()
    print("跳过：" + ("、".join(skipped) if skipped else "无"))
    print("本次只读，没有改文件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
