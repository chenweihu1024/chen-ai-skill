#!/usr/bin/env python3
"""Read-only project scan for project-master. Does not modify any files."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

SKIP_DIRS = {
    ".git",
    ".svn",
    ".hg",
    ".idea",
    ".vscode",
    ".gradle",
    ".venv",
    "venv",
    "node_modules",
    "vendor",
    "dist",
    "build",
    "target",
    "Pods",
    "DerivedData",
    "__pycache__",
    ".dart_tool",
    ".next",
    "coverage",
    "xcuserdata",
}

MARKER_NAMES = {
    "build.gradle.kts",
    "build.gradle",
    "settings.gradle.kts",
    "settings.gradle",
    "gradle.properties",
    "AndroidManifest.xml",
    "Podfile",
    "Podfile.lock",
    "Cartfile",
    "Package.swift",
    "Info.plist",
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "tsconfig.json",
    "go.mod",
    "go.sum",
    "Cargo.toml",
    "Cargo.lock",
    "pom.xml",
    "build.xml",
    "pyproject.toml",
    "requirements.txt",
    "setup.py",
    "Pipfile",
    "Gemfile",
    "composer.json",
    "pubspec.yaml",
    "CMakeLists.txt",
    "Makefile",
    "Dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "README.md",
    "README",
    "readme.md",
}

MARKER_SUFFIXES = (
    ".xcodeproj",
    ".xcworkspace",
    ".csproj",
    ".sln",
    ".gemspec",
)

LANG_BY_EXT = {
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".swift": "Swift",
    ".m": "Objective-C",
    ".mm": "Objective-C++",
    ".h": "C/C++ header",
    ".c": "C",
    ".cc": "C++",
    ".cpp": "C++",
    ".hpp": "C++",
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".go": "Go",
    ".rs": "Rust",
    ".rb": "Ruby",
    ".php": "PHP",
    ".cs": "C#",
    ".dart": "Dart",
    ".scala": "Scala",
    ".xml": "XML",
    ".gradle": "Gradle",
    ".json": "JSON",
    ".yml": "YAML",
    ".yaml": "YAML",
    ".md": "Markdown",
    ".sh": "Shell",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "CSS",
}

CODE_LANGS = {
    "Java",
    "Kotlin",
    "Swift",
    "Objective-C",
    "Objective-C++",
    "C",
    "C++",
    "Python",
    "JavaScript",
    "TypeScript",
    "Go",
    "Rust",
    "Ruby",
    "PHP",
    "C#",
    "Dart",
    "Scala",
}


def is_marker(name: str) -> bool:
    if name in MARKER_NAMES:
        return True
    return any(name.endswith(suffix) for suffix in MARKER_SUFFIXES)


def walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        rel_dir = Path(dirpath).relative_to(root)
        for dirname in list(dirnames):
            if is_marker(dirname):
                yield rel_dir / dirname, True
        for filename in filenames:
            yield rel_dir / filename, False


def read_text(path: Path, limit: int = 8000) -> str:
    try:
        data = path.read_bytes()[:limit]
    except OSError:
        return ""
    for encoding in ("utf-8", "utf-8-sig", "gb18030"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def first_heading(text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip()
        if stripped:
            return stripped[:80]
    return ""


def package_json_bits(text: str) -> dict:
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return {}
    if not isinstance(data, dict):
        return {}
    deps = {}
    for key in ("dependencies", "devDependencies"):
        value = data.get(key)
        if isinstance(value, dict):
            deps.update(value)
    return {
        "name": data.get("name") or "",
        "description": data.get("description") or "",
        "deps": sorted(deps),
    }


def classify(markers: set[str], languages: Counter, extras: dict) -> tuple[str, list[str]]:
    names = {Path(m).name for m in markers}
    reasons: list[str] = []
    kinds: list[str] = []

    android = bool(
        names
        & {
            "AndroidManifest.xml",
            "build.gradle.kts",
            "build.gradle",
            "settings.gradle.kts",
            "settings.gradle",
        }
    ) and (
        "AndroidManifest.xml" in names
        or languages.get("Kotlin", 0) + languages.get("Java", 0) > 0
        or any("android" in m.lower() for m in markers)
    )
    # Stronger Android: Manifest, or gradle plus android sources.
    if "AndroidManifest.xml" in names:
        android = True
        reasons.append("看到 AndroidManifest.xml")
    elif names & {"build.gradle.kts", "build.gradle", "settings.gradle.kts", "settings.gradle"}:
        if languages.get("Kotlin", 0) or languages.get("Java", 0):
            android = True
            reasons.append("看到 Gradle 构建文件，并且有 Java 或 Kotlin 源文件")

    ios = bool(
        names & {"Podfile", "Cartfile", "Package.swift"}
        or any(n.endswith(".xcodeproj") or n.endswith(".xcworkspace") for n in names)
        or languages.get("Swift", 0) + languages.get("Objective-C", 0) > 0
        and ("Info.plist" in names or any("xcodeproj" in m for m in markers))
    )
    if names & {"Podfile"} or any(n.endswith(".xcodeproj") or n.endswith(".xcworkspace") for n in names):
        ios = True
        reasons.append("看到 Podfile 或 Xcode 工程文件")
    elif languages.get("Swift", 0) and "Info.plist" in names:
        ios = True
        reasons.append("看到 Swift 源文件和 Info.plist")

    flutter = "pubspec.yaml" in names or languages.get("Dart", 0) > 0
    if flutter:
        reasons.append("看到 pubspec.yaml 或 Dart 源文件")
        kinds.append("Flutter")

    rn = False
    pkg = extras.get("package_json") or {}
    deps = set(pkg.get("deps") or [])
    if "react-native" in deps:
        rn = True
        reasons.append("package.json 依赖里有 react-native")
        kinds.append("React Native")

    if android:
        kinds.append("Android")
    if ios:
        kinds.append("iOS")

    if not kinds:
        if "go.mod" in names:
            kinds.append("Go")
            reasons.append("看到 go.mod")
        elif "Cargo.toml" in names:
            kinds.append("Rust")
            reasons.append("看到 Cargo.toml")
        elif "pom.xml" in names:
            kinds.append("Java")
            reasons.append("看到 pom.xml")
        elif names & {"pyproject.toml", "requirements.txt", "setup.py", "Pipfile"}:
            kinds.append("Python")
            reasons.append("看到 Python 项目标志文件")
        elif "package.json" in names:
            kinds.append("Node/前端")
            reasons.append("看到 package.json")
        elif names & {n for n in names if n.endswith(".csproj") or n.endswith(".sln")}:
            kinds.append("C#/.NET")
            reasons.append("看到 .csproj 或 .sln")
        elif any(languages.get(lang, 0) for lang in CODE_LANGS):
            top = max(CODE_LANGS, key=lambda lang: languages.get(lang, 0))
            kinds.append(top)
            reasons.append(f"没有常见标志文件，按源文件数量最多的语言记为 {top}")
        else:
            kinds.append("无法判断")
            reasons.append("没有扫到标志文件，也没有可统计的源文件")

    if android and ios and "Flutter" not in kinds and "React Native" not in kinds:
        label = "Android + iOS"
    elif len(kinds) == 1:
        label = kinds[0]
    else:
        label = " + ".join(kinds)
    return label, reasons


def direction_lines(root: Path, markers: list[str], extras: dict) -> list[str]:
    lines: list[str] = []
    readme = extras.get("readme_heading")
    if readme:
        lines.append(f"README 标题或首句：{readme}")
    pkg = extras.get("package_json") or {}
    if pkg.get("name") or pkg.get("description"):
        bits = " / ".join(x for x in (pkg.get("name"), pkg.get("description")) if x)
        lines.append(f"package.json：{bits}")
    go_mod = extras.get("go_module")
    if go_mod:
        lines.append(f"go.mod 模块：{go_mod}")
    cargo = extras.get("cargo_name")
    if cargo:
        lines.append(f"Cargo.toml 包名：{cargo}")
    pub = extras.get("pub_name")
    if pub:
        lines.append(f"pubspec.yaml 名称：{pub}")
    manifest_pkg = extras.get("android_package")
    if manifest_pkg:
        lines.append(f"Android 包名：{manifest_pkg}")
    if not lines:
        lines.append("没有读到 README、包名或模块名，方向只根据标志文件和语言分布判断")
    return lines


def scan(root: Path) -> dict:
    if not root.is_dir():
        raise SystemExit(f"不是目录：{root}")

    ext_files: Counter[str] = Counter()
    lang_files: Counter[str] = Counter()
    markers: list[str] = []
    extras: dict = {}
    file_count = 0

    for rel, is_dir in walk(root):
        name = rel.name
        rel_s = rel.as_posix()
        if is_dir:
            if is_marker(name):
                markers.append(rel_s)
            continue
        file_count += 1
        suffix = Path(name).suffix.lower()
        if suffix:
            ext_files[suffix] += 1
            lang = LANG_BY_EXT.get(suffix)
            if lang:
                lang_files[lang] += 1
        if is_marker(name):
            markers.append(rel_s)
            full = root / rel
            if name.lower() in {"readme.md", "readme"} and "readme_heading" not in extras:
                extras["readme_heading"] = first_heading(read_text(full))
            elif name == "package.json" and "package_json" not in extras:
                extras["package_json"] = package_json_bits(read_text(full, 20000))
            elif name == "go.mod" and "go_module" not in extras:
                match = re.search(r"^module\s+(\S+)", read_text(full), re.M)
                extras["go_module"] = match.group(1) if match else ""
            elif name == "Cargo.toml" and "cargo_name" not in extras:
                match = re.search(r'^name\s*=\s*"([^"]+)"', read_text(full), re.M)
                extras["cargo_name"] = match.group(1) if match else ""
            elif name == "pubspec.yaml" and "pub_name" not in extras:
                match = re.search(r"^name:\s*(\S+)", read_text(full), re.M)
                extras["pub_name"] = match.group(1) if match else ""
            elif name == "AndroidManifest.xml" and "android_package" not in extras:
                text = read_text(full)
                match = re.search(r'package="([^"]+)"', text)
                extras["android_package"] = match.group(1) if match else ""

    markers = sorted(set(markers))
    code_langs = Counter({k: v for k, v in lang_files.items() if k in CODE_LANGS})
    total_code = sum(code_langs.values()) or 1
    language_rows = [
        {
            "language": lang,
            "files": count,
            "share": round(count / total_code, 4),
        }
        for lang, count in code_langs.most_common()
    ]
    kind, reasons = classify(set(markers), lang_files, extras)
    return {
        "root": str(root.resolve()),
        "file_count": file_count,
        "kind": kind,
        "kind_reasons": reasons,
        "languages": language_rows,
        "extensions": [{"ext": ext, "files": n} for ext, n in ext_files.most_common(20)],
        "markers": markers,
        "direction": direction_lines(root, markers, extras),
        "read_only": True,
    }


def render(report: dict) -> str:
    lines = [
        "# 项目扫描",
        "",
        f"路径：{report['root']}",
        f"文件数：{report['file_count']}（已跳过依赖目录和构建产物）",
        f"类型：{report['kind']}",
        "依据：" + "；".join(report["kind_reasons"]),
        "",
        "## 主要语言",
        "",
        "| 语言 | 文件数 | 占代码文件 |",
        "| --- | --- | --- |",
    ]
    if report["languages"]:
        for row in report["languages"]:
            lines.append(f"| {row['language']} | {row['files']} | {row['share']:.0%} |")
    else:
        lines.append("| 无 | 0 |  |")
    lines += ["", "## 标志文件", ""]
    if report["markers"]:
        lines.extend(f"- {m}" for m in report["markers"][:80])
        if len(report["markers"]) > 80:
            lines.append(f"- ……其余 {len(report['markers']) - 80} 个未列出")
    else:
        lines.append("无")
    lines += ["", "## 方向线索", ""]
    lines.extend(f"- {item}" for item in report["direction"])
    lines += ["", "本次只读扫描，没有改任何项目文件。"]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="只读扫描项目类型、语言分布和标志文件")
    parser.add_argument("path", nargs="?", default=".", help="项目根目录，默认当前目录")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args()
    report = scan(Path(args.path))
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(render(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
