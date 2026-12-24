#!/usr/bin/env python3
"""Read-only bucketing of APK/AAB size reports."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

SIZE_RE = re.compile(
    r"(?P<name>\S.*?)\s+(?P<size>\d+(?:\.\d+)?)\s*(?P<unit>B|KB|MB|GB|bytes?)?\s*$",
    re.I,
)
UNIT = {"": 1, "B": 1, "BYTE": 1, "BYTES": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3}


def to_bytes(size: float, unit: str) -> float:
    return size * UNIT.get(unit.upper(), 1)


def bucket_for(name: str) -> str:
    lower = name.lower().replace("\\", "/")
    if "classes" in lower and lower.endswith(".dex") or lower.strip() in {"dex", "classes.dex"} or "/dex" in lower or lower.startswith("dex"):
        return "dex"
    if lower.endswith(".dex") or "classes.dex" in lower:
        return "dex"
    if "/lib/" in f"/{lower}" or lower.startswith("lib/") or lower.endswith(".so"):
        return "原生库"
    if lower.startswith("res/") or "/res/" in lower or "resources.arsc" in lower:
        return "资源"
    if lower.startswith("assets/") or "/assets/" in lower:
        return "assets"
    return "其他"


def parse_report(text: str) -> list[dict]:
    rows = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = SIZE_RE.search(line)
        if not match:
            continue
        name = match.group("name").strip(" :-|\t")
        if not name or name.lower() in {"name", "file", "entry"}:
            continue
        unit = match.group("unit") or "B"
        size = float(match.group("size"))
        rows.append({"name": name, "bytes": to_bytes(size, unit), "raw": line, "bucket": bucket_for(name)})
    return rows


def summarize(rows: list[dict]) -> dict:
    buckets = defaultdict(lambda: {"bytes": 0.0, "items": []})
    for row in rows:
        buckets[row["bucket"]]["bytes"] += row["bytes"]
        buckets[row["bucket"]]["items"].append(row)
    total = sum(v["bytes"] for v in buckets.values()) or 1.0
    order = ["dex", "原生库", "资源", "assets", "其他"]
    summary = []
    for name in order:
        data = buckets.get(name, {"bytes": 0.0, "items": []})
        top = sorted(data["items"], key=lambda r: -r["bytes"])[:5]
        summary.append(
            {
                "bucket": name,
                "bytes": data["bytes"],
                "share": data["bytes"] / total,
                "top": [{"name": i["name"], "bytes": i["bytes"]} for i in top],
            }
        )
    return {"total_bytes": total if rows else 0.0, "buckets": summary, "row_count": len(rows)}


def compare(now: dict, prev: dict) -> list[dict]:
    prev_map = {b["bucket"]: b["bytes"] for b in prev["buckets"]}
    rows = []
    biggest = None
    for bucket in now["buckets"]:
        before = prev_map.get(bucket["bucket"], 0.0)
        delta = bucket["bytes"] - before
        item = {"bucket": bucket["bucket"], "now": bucket["bytes"], "prev": before, "delta": delta}
        rows.append(item)
        if biggest is None or delta > biggest["delta"]:
            biggest = item
    return rows, biggest





def fmt(num: float) -> str:
    if num >= 1024**2:
        return f"{num / 1024**2:.2f} MB"
    if num >= 1024:
        return f"{num / 1024:.2f} KB"
    return f"{num:.0f} B"


def main() -> int:
    parser = argparse.ArgumentParser(description="只读归类包体积报告")
    parser.add_argument("report", help="本次报告文本")
    parser.add_argument("--prev", default="", help="上次报告文本")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    path = Path(args.report)
    if not path.is_file():
        print(f"找不到报告：{path}", file=sys.stderr)
        return 2
    now_rows = parse_report(path.read_text(encoding="utf-8", errors="replace"))
    if not now_rows:
        print("报告里没有解析到带大小的行", file=sys.stderr)
        return 2
    now = summarize(now_rows)
    prev = None
    deltas = None
    main_up = "未比"
    if args.prev:
        prev_path = Path(args.prev)
        if not prev_path.is_file():
            print(f"找不到上次报告：{prev_path}", file=sys.stderr)
            return 2
        prev = summarize(parse_report(prev_path.read_text(encoding="utf-8", errors="replace")))
        deltas, biggest = compare(now, prev)
        if biggest and biggest["delta"] > 0:
            main_up = biggest["bucket"]
    report = {"now": now, "prev": prev, "deltas": deltas, "main_increase": main_up, "read_only": True}
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    print("# 包体积归类")
    print()
    print(f"解析行数：{now['row_count']}")
    print(f"合计：{fmt(now['total_bytes'])}（按报告数字相加）")
    print()
    print("| 类别 | 这次 | 占比 |")
    print("| --- | --- | --- |")
    for bucket in now["buckets"]:
        print(f"| {bucket['bucket']} | {fmt(bucket['bytes'])} | {bucket['share']:.0%} |")
    print()
    print(f"主要上涨：{main_up}")
    if deltas:
        print()
        print("| 类别 | 上次 | 这次 | 差额 |")
        print("| --- | --- | --- | --- |")
        for row in deltas:
            print(f"| {row['bucket']} | {fmt(row['prev'])} | {fmt(row['now'])} | {fmt(row['delta'])} |")
    print()
    print("本次只读解析，没有改工程。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
