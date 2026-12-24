#!/usr/bin/env python3
"""Read-only bill reconcile: duplicates and jumps versus a previous bill."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

AMOUNT_RE = re.compile(r"(-?\d+(?:\.\d{1,2})?)\s*(?:元|RMB|CNY)?")
DATE_RE = re.compile(r"(\d{4}[-/.年]\d{1,2}[-/.月]\d{1,2}日?|\d{1,2}[-/.]\d{1,2})")


def parse_lines(text: str) -> list[dict]:
    rows = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        amounts = AMOUNT_RE.findall(line)
        if not amounts:
            continue
        amount = float(amounts[-1])
        date_m = DATE_RE.search(line)
        merchant = AMOUNT_RE.sub("", line)
        merchant = DATE_RE.sub("", merchant)
        merchant = re.sub(r"\s+", " ", merchant).strip(" :-|\t")
        rows.append(
            {
                "raw": line,
                "date": date_m.group(1) if date_m else "",
                "merchant": merchant or "未写出项目",
                "amount": amount,
            }
        )
    return rows


def duplicates(rows: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for row in rows:
        key = (row["merchant"], round(row["amount"], 2), row["date"])
        groups[key].append(row)
        key2 = (row["merchant"], round(row["amount"], 2), "")
        groups[key2].append(row)
    found = []
    seen = set()
    for key, items in groups.items():
        if len(items) < 2:
            continue
        stamp = (key[0], key[1], tuple(i["raw"] for i in items))
        if stamp in seen:
            continue
        # Prefer the dated grouping; skip the undated duplicate of the same pair.
        if key[2] == "" and any(
            other[0] == key[0] and other[1] == key[1] and other[2] != "" and len(groups[other]) >= 2
            for other in groups
        ):
            continue
        seen.add(stamp)
        found.append({"merchant": key[0], "amount": key[1], "date": key[2], "rows": [i["raw"] for i in items]})
    return found


def compare(now: list[dict], prev: list[dict]) -> dict:
    prev_map = defaultdict(float)
    now_map = defaultdict(float)
    for row in prev:
        prev_map[row["merchant"]] += row["amount"]
    for row in now:
        now_map[row["merchant"]] += row["amount"]
    jumps = []
    for name, amount in now_map.items():
        if name not in prev_map:
            continue
        before = prev_map[name]
        if before == 0:
            continue
        ratio = (amount - before) / abs(before)
        if ratio >= 0.30:
            jumps.append({"item": name, "prev": before, "now": amount, "delta": amount - before, "ratio": ratio})
    now_total = sum(r["amount"] for r in now)
    prev_total = sum(r["amount"] for r in prev)
    total_jump = None
    if prev_total:
        ratio = (now_total - prev_total) / abs(prev_total)
        if ratio >= 0.20:
            total_jump = {"prev": prev_total, "now": now_total, "delta": now_total - prev_total, "ratio": ratio}
    return {"item_jumps": jumps, "total_jump": total_jump, "now_total": now_total, "prev_total": prev_total}


def main() -> int:
    parser = argparse.ArgumentParser(description="只读核对比账单金额")
    parser.add_argument("bill", help="本次明细文本")
    parser.add_argument("--prev", default="", help="上次同类账单文本")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    path = Path(args.bill)
    if not path.is_file():
        print(f"找不到明细：{path}", file=sys.stderr)
        return 2
    rows = parse_lines(path.read_text(encoding="utf-8", errors="replace"))
    if not rows:
        print("明细里没有解析到金额", file=sys.stderr)
        return 2
    dups = duplicates(rows)
    comparison = None
    if args.prev:
        prev_path = Path(args.prev)
        if not prev_path.is_file():
            print(f"找不到上次账单：{prev_path}", file=sys.stderr)
            return 2
        comparison = compare(rows, parse_lines(prev_path.read_text(encoding="utf-8", errors="replace")))
    report = {
        "rows": rows,
        "duplicates": dups,
        "comparison": comparison,
        "compared": bool(args.prev),
        "read_only": True,
    }
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    print("# 账单比对")
    print()
    print(f"解析笔数：{len(rows)}")
    print(f"合计：{sum(r['amount'] for r in rows):.2f}")
    print()
    print("## 疑似重复")
    if dups:
        for item in dups:
            print(f"- {item['merchant']} {item['amount']}：")
            for raw in item["rows"]:
                print(f"  - {raw}")
    else:
        print("无")
    print()
    print("## 和上次差太多")
    if not comparison:
        print("没有上次账单，未比")
    else:
        if comparison["item_jumps"]:
            for jump in comparison["item_jumps"]:
                print(
                    f"- {jump['item']}：上次 {jump['prev']:.2f}，这次 {jump['now']:.2f}，差额 {jump['delta']:.2f}，比例 {jump['ratio']:.0%}"
                )
        else:
            print("同一项目没有高出 30% 以上")
        if comparison["total_jump"]:
            jump = comparison["total_jump"]
            print(
                f"- 合计：上次 {jump['prev']:.2f}，这次 {jump['now']:.2f}，差额 {jump['delta']:.2f}，比例 {jump['ratio']:.0%}"
            )
    print()
    print("金额照抄解析结果，看不清的行不会被补上。本次只读，没有改文件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
