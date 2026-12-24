#!/usr/bin/env python3
"""Read-only git weather stats for keyboard-weather. Does not modify the repo."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

LOCK_NAMES = {
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "bun.lock",
    "Cargo.lock",
    "go.sum",
    "poetry.lock",
    "composer.lock",
    "Gemfile.lock",
}
SKIP_DIR_PARTS = {"node_modules", "vendor", "dist", "build", "target"}
REVERT_RE = re.compile(r"revert|rollback|回滚|撤销|撤回", re.I)
PATCH_RE = re.compile(r"\b(fix|hotfix|fixup|oops)\b|修复|补丁|临时", re.I)
TICKET_RE = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b|#\d+")
PREFIX_RE = re.compile(r"^(feat|fix|chore|refactor|docs|style|test|perf|ci|build)(\(.+?\))?:\s*", re.I)
FLIP_PAIRS = [
    ("enable", "disable"),
    ("add", "remove"),
    ("on", "off"),
    ("开启", "关闭"),
    ("加入", "去掉"),
    ("取消", "恢复"),
    ("允许", "禁止"),
]


def run_git(repo: Path, args: list[str]) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "git 命令失败")
    return result.stdout


def skip_path(path: str) -> bool:
    parts = Path(path).parts
    name = Path(path).name
    if name in LOCK_NAMES:
        return True
    if any(part in SKIP_DIR_PARTS for part in parts):
        return True
    if name.endswith(".min.js") or name.endswith(".min.css"):
        return True
    lowered = path.lower()
    return "generated" in lowered


def parse_iso(value: str) -> datetime:
    return datetime.fromisoformat(value)


def is_night(dt: datetime) -> bool:
    hour = dt.hour
    return hour >= 23 or hour < 7


def is_revert(subject: str, body: str) -> bool:
    if subject.lower().startswith("revert"):
        return True
    if "This reverts commit" in body:
        return True
    return bool(REVERT_RE.search(subject))


def is_patch_subject(subject: str) -> bool:
    return bool(PATCH_RE.search(subject))


def load_commits(repo: Path, since: str | None, count: int | None) -> list[dict]:
    pretty = "%x1e%H%x09%h%x09%ad%x09%an%x09%s"
    args = ["log", "--date=iso-strict", f"--pretty=format:{pretty}", "--name-only"]
    body_args = ["log", "--date=iso-strict", "--pretty=format:%H%x1f%B%x1e"]
    if count is not None:
        args.extend(["-n", str(count)])
        body_args.extend(["-n", str(count)])
    elif since:
        args.append(f"--since={since}")
        body_args.append(f"--since={since}")
    raw = run_git(repo, args)
    bodies = {}
    for block in run_git(repo, body_args).split("\x1e"):
        block = block.strip("\n")
        if "\x1f" not in block:
            continue
        full, body = block.split("\x1f", 1)
        bodies[full.strip()] = body
    commits = []
    for block in raw.split("\x1e"):
        block = block.strip("\n")
        if not block.strip():
            continue
        lines = block.splitlines()
        header = lines[0]
        parts = header.split("\t")
        if len(parts) < 5:
            continue
        full, short, date, author, subject = parts[:5]
        body = bodies.get(full, "")
        paths = [line.strip() for line in lines[1:] if line.strip() and not skip_path(line.strip())]
        commits.append(
            {
                "full": full,
                "short": short,
                "date": date,
                "dt": parse_iso(date),
                "author": author,
                "subject": subject,
                "body": body,
                "paths": paths,
                "revert": is_revert(subject, body),
            }
        )
    commits.reverse()
    return commits


def mark_patches(commits: list[dict]) -> None:
    for i, commit in enumerate(commits):
        commit["patch"] = False
        if commit["revert"] or not is_patch_subject(commit["subject"]):
            continue
        window_start = commit["dt"] - timedelta(hours=48)
        earlier_paths = set()
        for prev in commits[:i]:
            if prev["dt"] >= window_start:
                earlier_paths.update(prev["paths"])
        if earlier_paths.intersection(commit["paths"]):
            commit["patch"] = True


def hot_files(commits: list[dict]) -> list[dict]:
    touches: dict[str, list[datetime]] = defaultdict(list)
    hashes: dict[str, list[str]] = defaultdict(list)
    for commit in commits:
        for path in set(commit["paths"]):
            touches[path].append(commit["dt"])
            hashes[path].append(commit["short"])
    hot = []
    for path, times in touches.items():
        times_sorted = sorted(times)
        burst = False
        for i, start in enumerate(times_sorted):
            n = 1
            for later in times_sorted[i + 1 :]:
                if later - start <= timedelta(hours=48):
                    n += 1
                else:
                    break
            if n >= 3:
                burst = True
                break
        if len(times) >= 5 or burst:
            hot.append(
                {
                    "path": path,
                    "touches": len(times),
                    "burst_48h": burst,
                    "commits": hashes[path][:8],
                }
            )
    hot.sort(key=lambda item: (-item["touches"], item["path"]))
    return hot


def added_blocks(diff: str) -> list[tuple[str, ...]]:
    blocks = []
    current: list[str] = []
    for line in diff.splitlines():
        if line.startswith("+") and not line.startswith("+++"):
            text = line[1:]
            if text.strip():
                current.append(text)
            elif current:
                if len(current) >= 3:
                    blocks.append(tuple(current))
                current = []
        else:
            if len(current) >= 3:
                blocks.append(tuple(current))
            current = []
    if len(current) >= 3:
        blocks.append(tuple(current))
    return blocks


def removed_blocks(diff: str) -> list[tuple[str, ...]]:
    blocks = []
    current: list[str] = []
    for line in diff.splitlines():
        if line.startswith("-") and not line.startswith("---"):
            text = line[1:]
            if text.strip():
                current.append(text)
            elif current:
                if len(current) >= 3:
                    blocks.append(tuple(current))
                current = []
        else:
            if len(current) >= 3:
                blocks.append(tuple(current))
            current = []
    if len(current) >= 3:
        blocks.append(tuple(current))
    return blocks


def hedge_count(repo: Path, path: str, since: str | None, count: int | None) -> dict:
    args = ["log", "-p", "-M", "--pretty=format:COMMIT%x09%h", "--", path]
    if count is not None:
        args[1:1] = ["-n", str(min(count, 20))]
    else:
        args[1:1] = ["-n", "20"]
        if since:
            args.insert(-2, f"--since={since}")
    try:
        raw = run_git(repo, args)
    except RuntimeError as exc:
        return {"hedges": 0, "note": f"未完成行级对冲：{exc}", "limited": True}
    seen_added: list[tuple[str, ...]] = []
    hedges = 0
    current_diff: list[str] = []
    chunks: list[str] = []
    for line in raw.splitlines():
        if line.startswith("COMMIT\t"):
            if current_diff:
                chunks.append("\n".join(current_diff))
            current_diff = []
        else:
            current_diff.append(line)
    if current_diff:
        chunks.append("\n".join(current_diff))
    # git log is newest first; reverse to chronological
    for diff in reversed(chunks):
        removed = removed_blocks(diff)
        added = added_blocks(diff)
        for block in removed:
            if block in seen_added:
                hedges += 1
        seen_added.extend(added)
        for block in added:
            # re-add after delete is also a hedge if we saw it removed earlier; skip extra tracking
            pass
    note = "只看了最近 20 次" if len(chunks) >= 20 else ""
    return {"hedges": hedges, "note": note, "limited": len(chunks) >= 20}


def tokenize_subject(subject: str) -> set[str]:
    text = PREFIX_RE.sub("", subject).strip()
    words = set(re.findall(r"[A-Za-z][A-Za-z0-9_-]{1,}|[\u4e00-\u9fff]{2,}", text))
    return {w.lower() if w.isascii() else w for w in words}


def cluster_commits(commits: list[dict]) -> list[dict]:
    clusters: list[dict] = []
    assigned = set()
    ticket_map: dict[str, list[int]] = defaultdict(list)
    for i, commit in enumerate(commits):
        tickets = TICKET_RE.findall(commit["subject"])
        for ticket in tickets:
            ticket_map[ticket].append(i)
    for ticket, indexes in ticket_map.items():
        if len(indexes) < 2:
            continue
        clusters.append({"title": ticket, "indexes": indexes, "kind": "ticket"})
        assigned.update(indexes)

    remaining = [i for i in range(len(commits)) if i not in assigned]
    used = set()
    for i in remaining:
        if i in used:
            continue
        group = [i]
        paths_i = set(commits[i]["paths"])
        words_i = tokenize_subject(commits[i]["subject"])
        for j in remaining:
            if j <= i or j in used:
                continue
            paths_j = set(commits[j]["paths"])
            if not paths_i or not paths_j:
                continue
            overlap = len(paths_i & paths_j)
            if overlap < 0.5 * len(paths_i) or overlap < 0.5 * len(paths_j):
                continue
            shared = words_i & tokenize_subject(commits[j]["subject"])
            if shared:
                group.append(j)
        if len(group) >= 2:
            title_words = tokenize_subject(commits[group[0]]["subject"])
            for idx in group[1:]:
                title_words &= tokenize_subject(commits[idx]["subject"])
            title = sorted(title_words)[0] if title_words else commits[group[0]]["subject"]
            clusters.append({"title": title, "indexes": group, "kind": "overlap"})
            used.update(group)
    result = []
    for cluster in clusters:
        subjects = [commits[i]["subject"] for i in cluster["indexes"]]
        flips = 0
        flip_notes = []
        for a in range(len(subjects)):
            for b in range(a + 1, len(subjects)):
                left, right = subjects[a].lower(), subjects[b].lower()
                for x, y in FLIP_PAIRS:
                    if (x in left and y in right) or (y in left and x in right):
                        flips += 1
                        flip_notes.append(f"{subjects[a]} ↔ {subjects[b]}")
                        break
        result.append(
            {
                "title": cluster["title"],
                "size": len(cluster["indexes"]),
                "flips": flips,
                "flip_notes": flip_notes[:4],
                "commits": [commits[i]["short"] for i in cluster["indexes"]][:8],
                "storm": len(cluster["indexes"]) >= 4 and flips >= 2,
            }
        )
    return result


def grade(report: dict) -> str:
    n = report["commit_count"]
    if n < 8:
        return "风力不明"
    revert_rate = report["revert"]["count"] / n
    file_storm = any(item.get("hedges", 0) >= 2 for item in report["hot_files"])
    req_storm = any(item["storm"] for item in report["clusters"])
    if revert_rate >= 0.25 and (file_storm or req_storm):
        return "台风"
    if file_storm or req_storm:
        return "局部雷暴"
    if report["hot_files"]:
        return "雷阵雨"
    night_share = report["night"]["count"] / n
    night_revert = report["night"]["revert_rate"]
    day_revert = report["day"]["revert_rate"]
    night_patch = report["night"]["patch_rate"]
    day_patch = report["day"]["patch_rate"]
    if night_share >= 0.40 and (night_revert > day_revert or night_patch > day_patch):
        return "多云"
    return "晴"


def rate(part: int, whole: int) -> float:
    return round(part / whole, 4) if whole else 0.0


def build(repo: Path, days: int, count: int | None) -> dict:
    inside = run_git(repo, ["rev-parse", "--is-inside-work-tree"]).strip()
    if inside != "true":
        raise RuntimeError("不是 git 仓库")
    branch = run_git(repo, ["branch", "--show-current"]).strip() or "(detached)"
    since = None if count is not None else f"{days} days ago"
    commits = load_commits(repo, since, count)
    mark_patches(commits)
    n = len(commits)
    revert_n = sum(1 for c in commits if c["revert"])
    patch_n = sum(1 for c in commits if c["patch"])
    night = [c for c in commits if is_night(c["dt"])]
    day = [c for c in commits if not is_night(c["dt"])]
    porcelain = run_git(repo, ["status", "--porcelain"])
    dirty = set()
    for line in porcelain.splitlines():
        path = line[3:].strip()
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        dirty.add(path)
    hot = hot_files(commits)
    for item in hot:
        hedge = hedge_count(repo, item["path"], since, count)
        item.update(hedge)
        item["raining"] = item["path"] in dirty
        item["level"] = "局部雷暴" if item["hedges"] >= 2 else "雷阵雨"
    authors = sorted({c["author"] for c in commits})
    report = {
        "repo": str(repo.resolve()),
        "branch": branch,
        "window": f"最近 {count} 次提交" if count is not None else f"最近 {days} 天",
        "commit_count": n,
        "authors": authors,
        "revert": {"count": revert_n, "total": n, "rate": rate(revert_n, n)},
        "patch": {"count": patch_n, "total": n, "rate": rate(patch_n, n)},
        "night": {
            "count": len(night),
            "total": n,
            "rate": rate(len(night), n),
            "revert_rate": rate(sum(1 for c in night if c["revert"]), len(night)),
            "patch_rate": rate(sum(1 for c in night if c["patch"]), len(night)),
            "hashes": [c["short"] for c in night][:8],
        },
        "day": {
            "count": len(day),
            "revert_rate": rate(sum(1 for c in day if c["revert"]), len(day)),
            "patch_rate": rate(sum(1 for c in day if c["patch"]), len(day)),
        },
        "hot_files": hot,
        "clusters": cluster_commits(commits),
        "commits": [
            {"short": c["short"], "date": c["date"], "subject": c["subject"], "revert": c["revert"], "patch": c["patch"]}
            for c in commits
        ],
        "read_only": True,
    }
    if commits:
        report["window_start"] = commits[0]["date"]
        report["window_end"] = commits[-1]["date"]
    else:
        report["window_start"] = ""
        report["window_end"] = ""
    report["grade"] = grade(report)
    return report


def render(report: dict) -> str:
    lines = [
        "# 键盘天气取数",
        "",
        f"仓库：{report['repo']}",
        f"分支：{report['branch']}",
        f"窗口：{report['window']}，{report['window_start']} → {report['window_end']}，{report['commit_count']} 次提交",
        f"总况：{report['grade']}",
        "",
        "## 风况",
        "",
        f"- 回滚率：{report['revert']['count']}/{report['revert']['total']}",
        f"- 补丁率：{report['patch']['count']}/{report['patch']['total']}",
        f"- 夜里占比：{report['night']['count']}/{report['night']['total']}",
        f"- 夜里回滚率：{report['night']['revert_rate']}",
        f"- 白天回滚率：{report['day']['revert_rate']}",
        f"- 夜里补丁率：{report['night']['patch_rate']}",
        f"- 白天补丁率：{report['day']['patch_rate']}",
        "",
        "## 热点文件",
        "",
    ]
    if report["hot_files"]:
        for item in report["hot_files"]:
            rain = "是" if item["raining"] else "否"
            note = f"；{item['note']}" if item.get("note") else ""
            lines.append(
                f"- {item['path']}：触碰 {item['touches']}，对冲 {item['hedges']}，{item['level']}，正在下雨：{rain}{note}"
            )
    else:
        lines.append("无")
    lines += ["", "## 需求簇", ""]
    storms = [c for c in report["clusters"] if c["size"] >= 4]
    if storms:
        for cluster in storms:
            lines.append(
                f"- {cluster['title']}：{cluster['size']} 次提交，翻转 {cluster['flips']}，局部雷暴：{'是' if cluster['storm'] else '否'}"
            )
    else:
        lines.append("无")
    lines += ["", "本次只读取 git 记录，没有改仓库。"]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="只读统计键盘天气信号")
    parser.add_argument("--repo", default=".", help="仓库路径")
    parser.add_argument("--days", type=int, default=14, help="窗口天数，默认 14")
    parser.add_argument("-n", type=int, default=None, help="最近 N 次提交")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        report = build(Path(args.repo), args.days, args.n)
    except RuntimeError as exc:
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
