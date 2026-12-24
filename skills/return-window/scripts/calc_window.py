#!/usr/bin/env python3
"""Read-only date arithmetic for return windows."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta


def parse_day(value: str) -> datetime:
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y.%m.%d", "%Y年%m月%d日"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    raise ValueError(f"无法解析日期：{value}")


def main() -> int:
    parser = argparse.ArgumentParser(description="计算退货窗口起止")
    parser.add_argument("--today", required=True, help="今天，YYYY-MM-DD")
    parser.add_argument("--start", required=True, help="起算日，签收日或下单日")
    parser.add_argument("--days", type=int, required=True, help="窗口天数")
    parser.add_argument("--start-kind", default="签收日", help="起算日种类")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        today = parse_day(args.today)
        start = parse_day(args.start)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if args.days <= 0:
        print("窗口天数必须为正", file=sys.stderr)
        return 2
    deadline = start + timedelta(days=args.days)
    if today < deadline:
        status = "还在窗口内"
    elif today.date() == deadline.date():
        status = "今天到期"
    else:
        status = "已过窗口"
    report = {
        "today": today.strftime("%Y-%m-%d"),
        "start": start.strftime("%Y-%m-%d"),
        "start_kind": args.start_kind,
        "days": args.days,
        "deadline": deadline.strftime("%Y-%m-%d"),
        "status": status,
        "remaining_days": (deadline.date() - today.date()).days,
        "read_only": True,
    }
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    print("# 退货窗口计算")
    print()
    print(f"今天：{report['today']}")
    print(f"起算：{report['start_kind']} {report['start']}")
    print(f"窗口：{report['days']} 天")
    print(f"截止：{report['deadline']}")
    print(f"状态：{report['status']}")
    print(f"剩余天数：{report['remaining_days']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
