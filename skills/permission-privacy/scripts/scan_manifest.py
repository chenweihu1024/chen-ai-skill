#!/usr/bin/env python3
"""Read-only scan of AndroidManifest permissions and related code hints."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DANGEROUS = {
    "ACCESS_FINE_LOCATION",
    "ACCESS_COARSE_LOCATION",
    "ACCESS_BACKGROUND_LOCATION",
    "CAMERA",
    "RECORD_AUDIO",
    "READ_CONTACTS",
    "WRITE_CONTACTS",
    "GET_ACCOUNTS",
    "READ_CALENDAR",
    "WRITE_CALENDAR",
    "READ_PHONE_STATE",
    "READ_PHONE_NUMBERS",
    "CALL_PHONE",
    "ANSWER_PHONE_CALLS",
    "READ_CALL_LOG",
    "WRITE_CALL_LOG",
    "ADD_VOICEMAIL",
    "USE_SIP",
    "PROCESS_OUTGOING_CALLS",
    "ACCEPT_HANDOVER",
    "SEND_SMS",
    "RECEIVE_SMS",
    "READ_SMS",
    "RECEIVE_WAP_PUSH",
    "RECEIVE_MMS",
    "BODY_SENSORS",
    "BODY_SENSORS_BACKGROUND",
    "ACTIVITY_RECOGNITION",
    "READ_EXTERNAL_STORAGE",
    "WRITE_EXTERNAL_STORAGE",
    "ACCESS_MEDIA_LOCATION",
    "READ_MEDIA_IMAGES",
    "READ_MEDIA_VIDEO",
    "READ_MEDIA_AUDIO",
    "READ_MEDIA_VISUAL_USER_SELECTED",
    "BLUETOOTH_SCAN",
    "BLUETOOTH_CONNECT",
    "BLUETOOTH_ADVERTISE",
    "NEARBY_WIFI_DEVICES",
    "UWB_RANGING",
    "POST_NOTIFICATIONS",
}

PERM_RE = re.compile(
    r"<uses-permission[^>]*android:name\s*=\s*\"([^\"]+)\"[^>]*(?:android:maxSdkVersion\s*=\s*\"([^\"]+)\")?",
    re.I,
)
PERM_RE_ALT = re.compile(
    r"<uses-permission[^>]*android:maxSdkVersion\s*=\s*\"([^\"]+)\"[^>]*android:name\s*=\s*\"([^\"]+)\"",
    re.I,
)
PACKAGE_RE = re.compile(r'\bpackage\s*=\s*"([^"]+)"')
EXPORTED_RE = re.compile(
    r"<(activity|service|receiver|provider)\b([^>]*)>",
    re.I,
)
CODE_HINTS = {
    "CAMERA": re.compile(r"\b(Camera|camera|takePicture|ACTION_IMAGE_CAPTURE)\b"),
    "RECORD_AUDIO": re.compile(r"\b(MediaRecorder|AudioRecord|RECORD_AUDIO)\b"),
    "ACCESS_FINE_LOCATION": re.compile(r"\b(LocationManager|FusedLocation|ACCESS_FINE_LOCATION|requestLocationUpdates)\b"),
    "ACCESS_COARSE_LOCATION": re.compile(r"\b(ACCESS_COARSE_LOCATION|LocationManager)\b"),
    "ACCESS_BACKGROUND_LOCATION": re.compile(r"\bACCESS_BACKGROUND_LOCATION\b"),
    "READ_CONTACTS": re.compile(r"\b(ContactsContract|READ_CONTACTS)\b"),
    "READ_EXTERNAL_STORAGE": re.compile(r"\b(READ_EXTERNAL_STORAGE|MediaStore)\b"),
    "POST_NOTIFICATIONS": re.compile(r"\b(POST_NOTIFICATIONS|NotificationManager)\b"),
    "BLUETOOTH_CONNECT": re.compile(r"\b(BluetoothAdapter|BLUETOOTH_CONNECT)\b"),
    "BLUETOOTH_SCAN": re.compile(r"\b(BLUETOOTH_SCAN|startScan)\b"),
}


def short_name(full: str) -> str:
    return full.rsplit(".", 1)[-1]


def parse_manifest(text: str) -> dict:
    package = ""
    match = PACKAGE_RE.search(text)
    if match:
        package = match.group(1)
    permissions = []
    seen = set()
    for match in PERM_RE.finditer(text):
        name = match.group(1)
        if name in seen:
            continue
        seen.add(name)
        permissions.append({"name": name, "short": short_name(name), "maxSdkVersion": match.group(2) or ""})
    for match in PERM_RE_ALT.finditer(text):
        name = match.group(2)
        if name in seen:
            continue
        seen.add(name)
        permissions.append({"name": name, "short": short_name(name), "maxSdkVersion": match.group(1)})
    components = []
    for match in EXPORTED_RE.finditer(text):
        attrs = match.group(2)
        name_m = re.search(r'android:name\s*=\s*"([^"]+)"', attrs)
        exp_m = re.search(r'android:exported\s*=\s*"([^"]+)"', attrs)
        components.append(
            {
                "type": match.group(1),
                "name": name_m.group(1) if name_m else "",
                "exported": exp_m.group(1) if exp_m else "未写出",
            }
        )
    queries = "<queries" in text
    dangerous = [p for p in permissions if p["short"] in DANGEROUS]
    normal = [p for p in permissions if p["short"] not in DANGEROUS]
    return {
        "package": package,
        "permissions": permissions,
        "dangerous": dangerous,
        "normal": normal,
        "components": components,
        "has_queries": queries,
    }


def scan_code(paths: list[Path]) -> dict[str, list[str]]:
    hits: dict[str, list[str]] = {key: [] for key in CODE_HINTS}
    for path in paths:
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for key, pattern in CODE_HINTS.items():
            if pattern.search(text):
                hits[key].append(str(path))
    return {k: v for k, v in hits.items() if v}


def collect_code(root: Path | None, files: list[str]) -> list[Path]:
    collected = [Path(f) for f in files]
    if root and root.is_dir():
        for path in root.rglob("*"):
            if path.suffix.lower() in {".java", ".kt"} and "build" not in path.parts:
                collected.append(path)
    return collected


def main() -> int:
    parser = argparse.ArgumentParser(description="只读扫描 Manifest 权限")
    parser.add_argument("manifest", help="AndroidManifest.xml 路径")
    parser.add_argument("--code", nargs="*", default=[], help="相关代码文件")
    parser.add_argument("--code-root", default="", help="可选，扫描该目录下的 Java/Kotlin")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    manifest = Path(args.manifest)
    if not manifest.is_file():
        print(f"找不到 Manifest：{manifest}", file=sys.stderr)
        return 2
    parsed = parse_manifest(manifest.read_text(encoding="utf-8", errors="replace"))
    code_root = Path(args.code_root) if args.code_root else None
    code_hits = scan_code(collect_code(code_root, args.code))
    declared = {p["short"] for p in parsed["permissions"]}
    used_undeclared = [name for name in code_hits if name not in declared]
    declared_unused = [p["short"] for p in parsed["dangerous"] if p["short"] not in code_hits]
    report = {
        "manifest": str(manifest),
        **parsed,
        "code_hits": code_hits,
        "used_undeclared": used_undeclared,
        "declared_unused": declared_unused if (args.code or args.code_root) else [],
        "code_provided": bool(args.code or args.code_root),
        "read_only": True,
    }
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
        return 0
    print("# 权限扫描")
    print()
    print(f"Manifest：{manifest}")
    print(f"包名：{parsed['package'] or '未提供'}")
    print()
    print("## 危险权限")
    if parsed["dangerous"]:
        for item in parsed["dangerous"]:
            extra = f"，maxSdkVersion={item['maxSdkVersion']}" if item["maxSdkVersion"] else ""
            hits = code_hits.get(item["short"])
            timing = "代码未提供，时机不明" if not report["code_provided"] else (
                "代码里看到相关调用：" + "、".join(hits) if hits else "声明了未见使用"
            )
            print(f"- {item['name']}{extra}：{timing}")
    else:
        print("这份清单里没有危险权限")
    print()
    print("普通权限：" + ("、".join(p["short"] for p in parsed["normal"]) or "无"))
    print("用了未声明：" + ("、".join(used_undeclared) or "无"))
    print("本次只读扫描，没有改文件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
