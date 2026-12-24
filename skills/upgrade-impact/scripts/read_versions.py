#!/usr/bin/env python3
"""Read-only extraction of Android SDK and Gradle versions from a project."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PATTERNS = {
    "compileSdk": re.compile(r"compileSdk(?:Version)?\s*[=:]?\s*[\"']?(\d+)"),
    "minSdk": re.compile(r"minSdk(?:Version)?\s*[=:]?\s*[\"']?(\d+)"),
    "targetSdk": re.compile(r"targetSdk(?:Version)?\s*[=:]?\s*[\"']?(\d+)"),
    "agp": re.compile(r"com\.android\.tools\.build:gradle:([0-9.]+)|id\([\"']com\.android\.application[\"']\)\s*version\s*[\"']([^\"']+)"),
    "kotlin": re.compile(r"org\.jetbrains\.kotlin(?:\.android)?:([0-9.]+)|kotlin\([\"']android[\"']\)\s*version\s*[\"']([^\"']+)"),
}

FILES = (
    "build.gradle",
    "build.gradle.kts",
    "settings.gradle",
    "settings.gradle.kts",
    "gradle.properties",
    "libs.versions.toml",
    "gradle/libs.versions.toml",
    "gradle/wrapper/gradle-wrapper.properties",
)


def scan_file(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    found = {}
    for key, pattern in PATTERNS.items():
        match = pattern.search(text)
        if match:
            found[key] = next(g for g in match.groups() if g)
    wrapper = re.search(r"gradle-([0-9.]+)-", text)
    if wrapper:
        found["gradle"] = wrapper.group(1)
    deps = re.findall(r"[\"']([A-Za-z0-9_.-]+:[A-Za-z0-9_.-]+:[A-Za-z0-9_.+-]+)[\"']", text)
    toml_deps = re.findall(r"^[\w-]+\s*=\s*\"([^\"]+)\"", text, re.M)
    return {"path": str(path), "versions": found, "dependencies": deps, "toml_values": toml_deps[:40]}


def collect(root: Path) -> list[Path]:
    found = []
    for rel in FILES:
        path = root / rel
        if path.is_file():
            found.append(path)
    for path in root.rglob("build.gradle*"):
        if any(part in {"build", ".gradle", "node_modules"} for part in path.parts):
            continue
        if path not in found:
            found.append(path)
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description="只读读取 SDK 与 Gradle 版本")
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    root = Path(args.root)
    if not root.is_dir():
        print(f"不是目录：{root}", file=sys.stderr)
        return 2
    files = collect(root)
    scanned = [scan_file(path) for path in files]
    merged = {}
    for item in scanned:
        for key, value in item["versions"].items():
            merged.setdefault(key, []).append({"value": value, "path": item["path"]})
    report = {"root": str(root.resolve()), "files": [str(p) for p in files], "versions": merged, "details": scanned, "read_only": True}
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    print("# 版本扫描")
    print()
    print(f"路径：{root.resolve()}")
    if not files:
        print("没有读到 Gradle 或版本文件")
        return 0
    print("读过：" + "、".join(str(p.relative_to(root)) if p.is_relative_to(root) else str(p) for p in files))
    print()
    for key in ("compileSdk", "minSdk", "targetSdk", "agp", "kotlin", "gradle"):
        rows = merged.get(key) or []
        if not rows:
            print(f"{key}：未读到")
            continue
        uniq = sorted({row["value"] for row in rows})
        print(f"{key}：{', '.join(uniq)}")
    print("本次只读扫描，没有改文件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
