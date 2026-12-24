#!/usr/bin/env python3
"""Arrange fetched AI news candidates into a dated timeline."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

KIND_ORDER = {"official": 0, "press": 1, "preprint": 2}
KIND_LABEL = {
    "official": "官方",
    "press": "可靠媒体",
    "preprint": "预印本",
}


def load_payload(path: str | None) -> dict:
    raw = sys.stdin.read() if not path or path == "-" else Path(path).read_text(encoding="utf-8")
    data = json.loads(raw)
    if isinstance(data, list):
        return {"items": data, "window": {}, "failed_sources": []}
    return data


def parse_published(value: str, tz: ZoneInfo) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tz)
    return dt.astimezone(tz)


def has_http_url(url: str) -> bool:
    parsed = urlparse(url or "")
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def classify(item: dict) -> str:
    if not has_http_url(item.get("url") or ""):
        return "dropped_no_link"
    if item.get("reliable") is False:
        return "unconfirmed"
    kind = item.get("source_kind") or ""
    if kind not in KIND_ORDER:
        return "unconfirmed"
    if not item.get("published"):
        return "undated"
    return "timeline"


def arrange(payload: dict, tz: ZoneInfo) -> dict:
    buckets = {
        "timeline": [],
        "undated": [],
        "unconfirmed": [],
        "dropped_no_link": [],
    }
    for raw in payload.get("items") or []:
        item = dict(raw)
        status = classify(item)
        published = parse_published(item.get("published") or "", tz)
        if published:
            item["local_date"] = published.date().isoformat()
            item["local_time"] = published.strftime("%H:%M")
            item["published_local"] = published.isoformat()
        else:
            item["local_date"] = ""
            item["local_time"] = ""
            item["published_local"] = ""
        buckets[status].append(item)

    buckets["timeline"].sort(
        key=lambda item: (
            item.get("published_local") or "",
            KIND_ORDER.get(item.get("source_kind"), 9),
            item.get("title") or "",
        )
    )
    grouped = defaultdict(list)
    for item in buckets["timeline"]:
        grouped[item["local_date"]].append(item)

    core = [item for item in buckets["timeline"] if item.get("core_vendor")]
    other = [item for item in buckets["timeline"] if not item.get("core_vendor")]
    return {
        "window": payload.get("window") or {},
        "timezone": str(tz),
        "failed_sources": payload.get("failed_sources") or [],
        "timeline": buckets["timeline"],
        "by_date": dict(grouped),
        "core_vendor_count": len(core),
        "other_count": len(other),
        "undated": buckets["undated"],
        "unconfirmed": buckets["unconfirmed"],
        "dropped_no_link": buckets["dropped_no_link"],
        "note": "时间线草稿仍须打开原文核对。预印本要标明尚未同行评审。",
    }


def render_item(item: dict) -> list[str]:
    vendors = "、".join(item.get("vendors") or []) or "其他 AI"
    kind = KIND_LABEL.get(item.get("source_kind"), item.get("source_kind") or "来源不明")
    lines = [
        f"##### {item.get('local_time') or '时间不明'}  {item.get('title')}",
        "",
        f"- 厂商：{vendors}",
        f"- 来源：{item.get('source')}（{kind}）",
        f"- 原文：{item.get('url')}",
    ]
    if item.get("source_kind") == "preprint":
        lines.append("- 说明：预印本，尚未写成已确认产品发布。")
    if item.get("summary"):
        lines.append(f"- 检索摘要：{item['summary']}")
    lines.append("")
    return lines


def render(report: dict) -> str:
    window = report.get("window") or {}
    lines = [
        "# AI 新闻时间线草稿",
        "",
        f"时区：{report['timezone']}",
    ]
    if window:
        choice = window.get("choice") or ""
        start = window.get("start_date") or window.get("start") or ""
        end = window.get("end_date") or window.get("end") or ""
        label = f"{choice}，" if choice else ""
        lines.append(f"窗口：{label}{start} → {end}")
    lines += [
        f"已排进时间线：{len(report['timeline'])} 条"
        f"（主流厂商 {report['core_vendor_count']}，其他 {report['other_count']}）",
        "",
    ]
    if report["failed_sources"]:
        lines += ["## 未取到的来源", ""]
        lines += [f"- {item}" for item in report["failed_sources"]]
        lines.append("")

    lines += ["## 时间线", ""]
    if not report["by_date"]:
        lines += ["这个窗口里没有带可靠来源和原文链接的条目。", ""]
    for day in sorted(report["by_date"]):
        lines += [f"### {day}", ""]
        day_items = report["by_date"][day]
        core_items = [item for item in day_items if item.get("core_vendor")]
        other_items = [item for item in day_items if not item.get("core_vendor")]
        if core_items:
            lines += ["#### 主流大模型厂商", ""]
            for item in core_items:
                lines += render_item(item)
        if other_items:
            lines += ["#### 其他 AI 动态", ""]
            for item in other_items:
                lines += render_item(item)

    def extra_section(title: str, items: list[dict], empty: str) -> None:
        lines.append(f"## {title}")
        lines.append("")
        if not items:
            lines.append(empty)
            lines.append("")
            return
        for item in items:
            url = item.get("url") or "无链接"
            lines.append(f"- {item.get('title') or '无标题'} | {url}")
        lines.append("")

    extra_section("有来源但日期不明", report["undated"], "无")
    extra_section("未确认，不写入已确认新闻", report["unconfirmed"], "无")
    extra_section("没有原文链接，已排除", report["dropped_no_link"], "无")
    lines.append("草稿里的摘要来自检索，不能代替打开原文后的核对。")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="把新闻候选排成时间线")
    parser.add_argument("input", nargs="?", default="-", help="fetch_news.py --json 的输出文件，默认 stdin")
    parser.add_argument("--tz", default="Asia/Shanghai")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        payload = load_payload(args.input)
        report = arrange(payload, ZoneInfo(args.tz))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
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
