#!/usr/bin/env python3
"""Read-only scan of contract sentences for the four skim buckets."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BUCKETS = {
    "自动续费": re.compile(r"自动续|自动延长|默认续|连续包月|继续扣费|续期|自动续订"),
    "退订": re.compile(r"退订|取消|解除|退租|退保|冷静期|试用期|终止本|停止服务|退款"),
    "违约金": re.compile(r"违约金|罚金|赔偿|滞纳|押金不退|扣除|违约责任"),
    "通知期限": re.compile(r"提前\s*\d+\s*[日天]|通知|书面|催告|逾期视为|日前告知"),
}
CLAUSE_RE = re.compile(r"(第[零一二三四五六七八九十百0-9]+条|[0-9]+(?:\.[0-9]+)*)")


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？；\n])", text)
    return [p.strip() for p in parts if p.strip()]


def scan(text: str) -> dict:
    buckets = {name: [] for name in BUCKETS}
    for sentence in split_sentences(text):
        clause = ""
        match = CLAUSE_RE.search(sentence)
        if match:
            clause = match.group(1)
        for name, pattern in BUCKETS.items():
            if pattern.search(sentence):
                buckets[name].append({"clause": clause, "sentence": sentence})
    missing = [name for name, rows in buckets.items() if not rows]
    return {"buckets": buckets, "missing": missing, "read_only": True}


def main() -> int:
    parser = argparse.ArgumentParser(description="只读扫描合同四栏相关句子")
    parser.add_argument("path", help="合同或条款文本")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    path = Path(args.path)
    if not path.is_file():
        print(f"找不到文本：{path}", file=sys.stderr)
        return 2
    report = scan(path.read_text(encoding="utf-8", errors="replace"))
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    print("# 条款扫描")
    print()
    for name, rows in report["buckets"].items():
        print(f"## {name}")
        if not rows:
            print("原文没写")
        else:
            for row in rows:
                print(f"- {row['sentence']}")
        print()
    print("本次只读扫描，没有改文件。判断仍以原文为准。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
