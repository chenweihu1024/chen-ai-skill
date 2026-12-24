#!/usr/bin/env python3
"""Read-only scan of chat text: mask secrets and collect date phrases."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CODE_RE = re.compile(r"(验证码|校验码|code)[^\d]{0,6}(\d{4,8})", re.I)
CARD_RE = re.compile(r"\b(\d{12,19})\b")
PASSWORD_RE = re.compile(r"(密码|password|passwd)[:：\s]*(\S+)", re.I)
DATE_RE = re.compile(
    r"(\d{4}[-/.年]\d{1,2}[-/.月]\d{1,2}日?|明天|后天|今天|今晚|周五|周一|周二|周三|周四|周六|周日|月底|这周|下周)"
)
PROMISE_RE = re.compile(r"(好的?|行|没问题|我来|交给我|发给你|打款|我去改|答应)")
UNPROMISE_RE = re.compile(r"(我看看|回头说|尽量|有空再弄|要不明天)")


def mask(text: str) -> str:
    text = CODE_RE.sub(lambda m: f"{m.group(1)} ****", text)
    text = PASSWORD_RE.sub(lambda m: f"{m.group(1)}: ****", text)

    def mask_card(match: re.Match) -> str:
        digits = match.group(1)
        return "*" * (len(digits) - 4) + digits[-4:]

    return CARD_RE.sub(mask_card, text)


def scan(text: str) -> dict:
    dates = []
    promises = []
    unclear = []
    for i, line in enumerate(text.splitlines(), 1):
        for match in DATE_RE.finditer(line):
            dates.append({"line": i, "phrase": match.group(1), "raw": line.strip()})
        if PROMISE_RE.search(line):
            promises.append({"line": i, "raw": line.strip()})
        if UNPROMISE_RE.search(line):
            unclear.append({"line": i, "raw": line.strip()})
    return {
        "masked": mask(text),
        "dates": dates,
        "promise_candidates": promises,
        "unpromised_candidates": unclear,
        "had_secret": mask(text) != text,
        "read_only": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="只读扫描聊天里的日期和需打码内容")
    parser.add_argument("path", help="聊天或短信文本")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    path = Path(args.path)
    if not path.is_file():
        print(f"找不到聊天文本：{path}", file=sys.stderr)
        return 2
    report = scan(path.read_text(encoding="utf-8", errors="replace"))
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    print("# 聊天扫描")
    print()
    print("需要打码：" + ("是" if report["had_secret"] else "否"))
    print()
    print("## 打码后的文本")
    print()
    print(report["masked"].rstrip())
    print()
    print("## 日期短语")
    if report["dates"]:
        for item in report["dates"]:
            print(f"- 第{item['line']}行 {item['phrase']}：{item['raw']}")
    else:
        print("无")
    print()
    print("## 像答应的句子")
    if report["promise_candidates"]:
        for item in report["promise_candidates"]:
            print(f"- 第{item['line']}行：{item['raw']}")
    else:
        print("无")
    print()
    print("## 未答应候选")
    if report["unpromised_candidates"]:
        for item in report["unpromised_candidates"]:
            print(f"- 第{item['line']}行：{item['raw']}")
    else:
        print("无")
    print()
    print("承诺是否成立仍按 rules.md 判断。本次只读，没有改文件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
