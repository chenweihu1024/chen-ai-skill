#!/usr/bin/env python3
"""Read-only static hints for Java acceptance: prints, secrets, concat SQL."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PRINT_RE = re.compile(r"System\.(out|err)\.print|printStackTrace\s*\(")
SECRET_RE = re.compile(
    r"(?i)(password|passwd|secret|api[_-]?key|token|access[_-]?key)\s*[=:]\s*\"[^\"]{4,}\""
)
SQL_RE = re.compile(r"(?i)(select|insert|update|delete).*\+|\"\s*\+\s*\w+")
LOG_RE = re.compile(r"log(?:ger)?\.(info|debug|warn|error)\(.*\+")


def iter_java(paths: list[Path]) -> list[Path]:
    files = []
    for path in paths:
        if path.is_file() and path.suffix == ".java":
            files.append(path)
        elif path.is_dir():
            files.extend(p for p in path.rglob("*.java") if "build" not in p.parts)
    return files


def scan_file(path: Path) -> list[dict]:
    hits = []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return hits
    for i, line in enumerate(lines, 1):
        if PRINT_RE.search(line):
            hits.append({"file": str(path), "line": i, "kind": "print", "text": line.strip()})
        if SECRET_RE.search(line):
            hits.append({"file": str(path), "line": i, "kind": "secret", "text": line.strip()})
        if SQL_RE.search(line) and ("sql" in line.lower() or "select" in line.lower() or "update" in line.lower()):
            hits.append({"file": str(path), "line": i, "kind": "sql_concat", "text": line.strip()})
        if LOG_RE.search(line):
            hits.append({"file": str(path), "line": i, "kind": "log_concat", "text": line.strip()})
    return hits


def main() -> int:
    parser = argparse.ArgumentParser(description="只读扫描 Java 静态与安全线索")
    parser.add_argument("paths", nargs="+", help="Java 文件或目录")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    files = iter_java([Path(p) for p in args.paths])
    if not files:
        print("没有找到 Java 文件", file=sys.stderr)
        return 2
    hits = []
    for path in files:
        hits.extend(scan_file(path))
    report = {"files": [str(p) for p in files], "hits": hits, "read_only": True}
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    print("# Java 扫描")
    print()
    print(f"文件数：{len(files)}")
    if not hits:
        print("没有扫到 System.out、写死密钥、SQL 拼接或日志拼接")
    for hit in hits:
        print(f"- {hit['kind']} {hit['file']}:{hit['line']} {hit['text']}")
    print("本次只读扫描。项目若已有 Checkstyle 等工具，仍要另跑那些命令。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
