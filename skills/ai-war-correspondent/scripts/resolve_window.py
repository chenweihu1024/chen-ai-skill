#!/usr/bin/env python3
"""Resolve AI战地记者 timeline choices into a concrete date window."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

CHOICES = {
    "today": "今天",
    "yesterday": "昨天",
    "3d": "近3天",
    "week": "近一周",
    "month": "近一个月",
}

ALIASES = {
    "今天": "today",
    "today": "today",
    "1": "today",
    "昨天": "yesterday",
    "yesterday": "yesterday",
    "2": "yesterday",
    "近3天": "3d",
    "近三天": "3d",
    "3d": "3d",
    "3": "3d",
    "近一周": "week",
    "近1周": "week",
    "一周": "week",
    "week": "week",
    "4": "week",
    "近一个月": "month",
    "近一月": "month",
    "一个月": "month",
    "month": "month",
    "5": "month",
}


def parse_today(value: str | None, tz: ZoneInfo) -> date:
    if not value:
        return datetime.now(tz).date()
    return date.fromisoformat(value)


def window_for(choice_key: str, today: date, tz: ZoneInfo) -> dict:
    if choice_key == "today":
        start_day, end_day = today, today
    elif choice_key == "yesterday":
        start_day = end_day = today - timedelta(days=1)
    elif choice_key == "3d":
        start_day, end_day = today - timedelta(days=2), today
    elif choice_key == "week":
        start_day, end_day = today - timedelta(days=6), today
    elif choice_key == "month":
        start_day, end_day = today - timedelta(days=29), today
    else:
        raise ValueError(f"未知时间线：{choice_key}")

    start = datetime.combine(start_day, time.min, tzinfo=tz)
    end = datetime.combine(end_day, time.max, tzinfo=tz)
    return {
        "choice": CHOICES[choice_key],
        "choice_key": choice_key,
        "timezone": str(tz),
        "today": today.isoformat(),
        "start_date": start_day.isoformat(),
        "end_date": end_day.isoformat(),
        "start": start.isoformat(),
        "end": end.isoformat(),
        "inclusive_days": (end_day - start_day).days + 1,
    }


def render(report: dict) -> str:
    return (
        f"时间线：{report['choice']}\n"
        f"时区：{report['timezone']}\n"
        f"今天：{report['today']}\n"
        f"窗口：{report['start_date']} → {report['end_date']}"
        f"（{report['inclusive_days']} 天，含首尾）\n"
        f"起：{report['start']}\n"
        f"止：{report['end']}\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="把时间线选项换成具体日期窗口")
    parser.add_argument("--choice", required=True, help="今天 / 昨天 / 近3天 / 近一周 / 近一个月")
    parser.add_argument("--today", help="用户声明的今天，YYYY-MM-DD。不给则用当前日期")
    parser.add_argument("--tz", default="Asia/Shanghai", help="时区，默认 Asia/Shanghai")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    key = ALIASES.get(args.choice.strip())
    if not key:
        print(
            "时间线只能是：今天、昨天、近3天、近一周、近一个月。",
            file=sys.stderr,
        )
        return 2
    try:
        tz = ZoneInfo(args.tz)
        today = parse_today(args.today, tz)
        report = window_for(key, today, tz)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(render(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
