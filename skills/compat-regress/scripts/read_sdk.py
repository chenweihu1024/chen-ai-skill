#!/usr/bin/env python3
"""Read-only extraction of minSdk and targetSdk for compat-regress."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MIN_RE = re.compile(r"minSdk(?:Version)?\s*[=:]?\s*[\"']?(\d+)")
TARGET_RE = re.compile(r"targetSdk(?:Version)?\s*[=:]?\s*[\"']?(\d+)")


def scan(root: Path) -> dict:
    mins, targets, files = [], [], []
    for path in list(root.rglob("build.gradle")) + list(root.rglob("build.gradle.kts")):
        if any(part in {"build", ".gradle", "node_modules"} for part in path.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        files.append(str(path))
        mins.extend(MIN_RE.findall(text))
        targets.extend(TARGET_RE.findall(text))
    min_sdk = min((int(x) for x in mins), default=None)
    target_sdk = max((int(x) for x in targets), default=None)
    versions = []
    if min_sdk is not None and target_sdk is not None:
        mid = (min_sdk + target_sdk) // 2
        versions = [
            {"role": "最低支持", "api": min_sdk},
            {"role": "中间版本", "api": mid if mid not in {min_sdk, target_sdk} else min_sdk},
            {"role": "target 对应", "api": target_sdk},
        ]
    return {
        "root": str(root.resolve()),
        "files": files,
        "minSdk": min_sdk,
        "targetSdk": target_sdk,
        "suggested_apis": versions,
        "read_only": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="只读读取 minSdk 和 targetSdk")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    root = Path(args.root)
    if not root.is_dir():
        print(f"不是目录：{root}", file=sys.stderr)
        return 2
    report = scan(root)
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    print("# SDK 范围")
    print()
    print(f"路径：{report['root']}")
    print(f"minSdk：{report['minSdk'] if report['minSdk'] is not None else '未提供'}")
    print(f"targetSdk：{report['targetSdk'] if report['targetSdk'] is not None else '未提供'}")
    if report["suggested_apis"]:
        print("建议覆盖的 API：")
        for item in report["suggested_apis"]:
            print(f"- {item['role']}：{item['api']}")
    else:
        print("支持范围未提供")
    print("本次只读扫描，没有改文件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
