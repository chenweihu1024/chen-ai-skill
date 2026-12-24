#!/usr/bin/env python3
"""Read-only parse of Android crash stacks and logcat snippets."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

FATAL_RE = re.compile(r"FATAL EXCEPTION:\s*(.+)")
EXC_RE = re.compile(r"^([a-zA-Z0-9_.]+(?:Exception|Error|Throwable))(?::\s*(.*))?$")
CAUSE_RE = re.compile(r"^Caused by:\s*([a-zA-Z0-9_.]+(?:Exception|Error|Throwable))(?::\s*(.*))?$")
AT_RE = re.compile(r"^\s*at\s+([^\s(]+)\(([^)]*)\)")
PROCESS_RE = re.compile(r"Process:\s*([^,]+)")
ANR_RE = re.compile(r"ANR in\s+(\S+)")
SKIPPED_RE = re.compile(r"Skipped\s+\d+\s+frames")

LIFECYCLE_HINTS = (
    "Fragment not attached",
    "onSaveInstanceState",
    "Activity has been destroyed",
    "View not attached to window",
    "WindowLeaked",
    "has leaked window",
    "BadTokenException",
)
NPE_HINTS = (
    "NullPointerException",
    "lateinit property",
    "on a null object reference",
    "Parameter specified as non-null is null",
)
MAIN_HINTS = (
    "ANR in",
    "Input dispatching timed out",
    "Broadcast of Intent",
    "executing service",
)


def app_frame(frame: str, package: str) -> bool:
    if package and frame.startswith(package):
        return True
    if frame.startswith("android.") or frame.startswith("java.") or frame.startswith("kotlin.") or frame.startswith("androidx."):
        return False
    if frame.startswith("com.android.") or frame.startswith("dalvik."):
        return False
    return "." in frame


def classify(text: str, exception: str, message: str) -> str:
    blob = f"{exception} {message} {text}"
    if any(h in blob for h in MAIN_HINTS) or (SKIPPED_RE.search(text) and "FATAL EXCEPTION" not in text):
        if "NullPointerException" in exception and "ANR in" not in text and "Input dispatching timed out" not in text:
            return "空指针"
        return "主线程耗时"
    if any(h in blob for h in LIFECYCLE_HINTS) or exception.endswith("BadTokenException"):
        return "生命周期"
    if any(h in blob for h in NPE_HINTS) or exception.endswith("NullPointerException"):
        return "空指针"
    if exception:
        return "其他"
    return "无法判断"


def parse(text: str) -> dict:
    lines = text.splitlines()
    thread = ""
    process = ""
    exception = ""
    message = ""
    cause_exc = ""
    cause_msg = ""
    frames = []
    cause_frames = []
    in_cause = False
    for line in lines:
        fatal = FATAL_RE.search(line)
        if fatal:
            thread = fatal.group(1).strip()
        proc = PROCESS_RE.search(line)
        if proc:
            process = proc.group(1).strip()
        stripped = line.split("AndroidRuntime:", 1)[-1].strip() if "AndroidRuntime:" in line else line.strip()
        cause = CAUSE_RE.match(stripped)
        if cause:
            in_cause = True
            cause_exc = cause.group(1)
            cause_msg = cause.group(2) or ""
            continue
        if not exception:
            exc = EXC_RE.match(stripped)
            if exc and ("Exception" in exc.group(1) or "Error" in exc.group(1)):
                exception = exc.group(1)
                message = exc.group(2) or ""
        at = AT_RE.match(stripped) or AT_RE.match(line)
        if at:
            item = {"frame": at.group(1), "location": at.group(2)}
            if in_cause:
                cause_frames.append(item)
            else:
                frames.append(item)
    package = process
    chosen_frames = cause_frames or frames
    chosen_exc = cause_exc or exception
    chosen_msg = cause_msg or message
    app = [f for f in chosen_frames if app_frame(f["frame"], package)]
    top = app[0] if app else (chosen_frames[0] if chosen_frames else None)
    kind = classify(text, chosen_exc, chosen_msg)
    anr = ANR_RE.search(text)
    return {
        "process": process,
        "thread": thread or ("main" if "FATAL EXCEPTION: main" in text else ""),
        "exception": chosen_exc,
        "message": chosen_msg,
        "outer_exception": exception,
        "top_app_frame": top,
        "app_frames": app[:8],
        "kind": kind,
        "anr": anr.group(1) if anr else "",
        "obfuscated": bool(top and re.fullmatch(r"(?:[a-z]\.)+[a-z]", top["frame"].rsplit(".", 1)[0] if top else "")),
        "read_only": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="只读解析崩溃栈")
    parser.add_argument("path", nargs="?", help="栈文件。省略则读标准输入")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.path:
        text = Path(args.path).read_text(encoding="utf-8", errors="replace")
    else:
        text = sys.stdin.read()
    if not text.strip():
        print("没有栈或 logcat", file=sys.stderr)
        return 2
    report = parse(text)
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    top = report["top_app_frame"]
    print("# 崩溃栈解析")
    print()
    print(f"进程：{report['process'] or '未提供'}")
    print(f"线程：{report['thread'] or '未提供'}")
    print(f"异常：{report['exception'] or '未提供'} {report['message']}".rstrip())
    if top:
        print(f"最可能的应用帧：{top['frame']} ({top['location']})")
    else:
        print("最可能的应用帧：未找到")
    print(f"主因初判：{report['kind']}")
    print("本次只读解析，没有改代码。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
