#!/usr/bin/env python3
"""Read-only static hints for Kotlin acceptance."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PRINT_RE = re.compile(r"\bprint(?:ln)?\s*\(")
BANG_RE = re.compile(r"!!")
LATE_RE = re.compile(r"\blateinit\b")
GLOBAL_RE = re.compile(r"\bGlobalScope\b")
SECRET_RE = re.compile(
    r"(?i)(password|passwd|secret|api[_-]?key|token|access[_-]?key)\s*[=:]\s*\"[^\"]{4,}\""
)
SQL_RE = re.compile(r"""(?i)(select|insert|update|delete).*\$\{""")


def iter_kt(paths: list[Path]) -> list[Path]:
    files = []
    for path in paths:
        if path.is_file() and path.suffix == ".kt":
            files.append(path)
        elif path.is_dir():
            files.extend(p for p in path.rglob("*.kt") if "build" not in p.parts)
    return files


def scan_file(path: Path) -> list[dict]:
    hits = []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return hits
    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith("//"):
            continue
        checks = [
            ("print", PRINT_RE),
            ("bang", BANG_RE),
            ("lateinit", LATE_RE),
            ("globalscope", GLOBAL_RE),
            ("secret", SECRET_RE),
            ("sql_template", SQL_RE),
        ]
        for kind, pattern in checks:
            if pattern.search(line):
                hits.append({"file": str(path), "line": i, "kind": kind, "text": stripped})
    return hits


def main() -> int:
    parser = argparse.ArgumentParser(description="只读扫描 Kotlin 静态与安全线索")
    parser.add_argument("paths", nargs="+", help="Kotlin 文件或目录")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    files = iter_kt([Path(p) for p in args.paths])
    if not files:
        print("没有找到 Kotlin 文件", file=sys.stderr)
        return 2
    hits = []
    for path in files:
        hits.extend(scan_file(path))
    report = {"files": [str(p) for p in files], "hits": hits, "read_only": True}
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    print("# Kotlin 扫描")
    print()
    print(f"文件数：{len(files)}")
    if not hits:
        print("没有扫到 println、!!、lateinit、GlobalScope、写死密钥或 SQL 模板拼接")
    for hit in hits:
        print(f"- {hit['kind']} {hit['file']}:{hit['line']} {hit['text']}")
    print("本次只读扫描。项目若已有 detekt 等工具，仍要另跑那些命令。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
