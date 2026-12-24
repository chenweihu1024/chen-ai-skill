#!/usr/bin/env python3
"""Read-only syntax and lint dispatch for project-master. Does not modify files."""

from __future__ import annotations

import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

SKIP_DIR_NAMES = {".git"}


def collect_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_file():
            files.append(path)
        elif path.is_dir():
            for dirpath, dirnames, filenames in os.walk(path):
                dirnames[:] = [d for d in dirnames if d not in SKIP_DIR_NAMES]
                for name in filenames:
                    files.append(Path(dirpath) / name)
        else:
            files.append(path)
    return files


def run_cmd(cmd: list[str]) -> tuple[int, str]:
    result = subprocess.run(cmd, check=False, capture_output=True, text=True)
    output = (result.stdout or "") + (result.stderr or "")
    return result.returncode, output.strip()


def check_python(path: Path) -> dict:
    try:
        source = path.read_text(encoding="utf-8")
        ast.parse(source, filename=str(path))
        core = {"ok": True, "tool": "ast.parse", "detail": "语法通过"}
    except SyntaxError as exc:
        core = {
            "ok": False,
            "tool": "ast.parse",
            "detail": f"{exc.msg} (行 {exc.lineno})",
        }
    except OSError as exc:
        return {"path": str(path), "kind": "Python", "ok": False, "tool": "read", "detail": str(exc)}
    extra = None
    if shutil.which("ruff"):
        code, output = run_cmd(["ruff", "check", str(path)])
        extra = {"tool": "ruff", "ok": code == 0, "detail": output or "无输出"}
    elif shutil.which("python3"):
        env = os.environ.copy()
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        compiled = subprocess.run(
            ["python3", "-m", "py_compile", str(path)],
            check=False,
            capture_output=True,
            text=True,
            env=env,
        )
        output = ((compiled.stdout or "") + (compiled.stderr or "")).strip()
        extra = {"tool": "py_compile", "ok": compiled.returncode == 0, "detail": output or "编译通过"}
    result = {"path": str(path), "kind": "Python", **core}
    if extra:
        result["lint"] = extra
        if not extra["ok"]:
            result["ok"] = False
    return result


def check_json(path: Path) -> dict:
    try:
        json.loads(path.read_text(encoding="utf-8"))
        return {"path": str(path), "kind": "JSON", "ok": True, "tool": "json.loads", "detail": "语法通过"}
    except Exception as exc:  # noqa: BLE001
        return {"path": str(path), "kind": "JSON", "ok": False, "tool": "json.loads", "detail": str(exc)}


def check_xml(path: Path) -> dict:
    try:
        ET.parse(path)
        return {"path": str(path), "kind": "XML", "ok": True, "tool": "xml.etree", "detail": "语法通过"}
    except Exception as exc:  # noqa: BLE001
        return {"path": str(path), "kind": "XML", "ok": False, "tool": "xml.etree", "detail": str(exc)}


def check_js(path: Path) -> dict:
    if shutil.which("node"):
        code, output = run_cmd(["node", "--check", str(path)])
        result = {
            "path": str(path),
            "kind": "JavaScript",
            "ok": code == 0,
            "tool": "node --check",
            "detail": output or ("语法通过" if code == 0 else "语法未通过"),
        }
        eslint = shutil.which("eslint")
        if eslint:
            lint_code, lint_out = run_cmd([eslint, str(path)])
            result["lint"] = {"tool": "eslint", "ok": lint_code == 0, "detail": lint_out or "无输出"}
            if lint_code != 0:
                result["ok"] = False
        return result
    return {
        "path": str(path),
        "kind": "JavaScript",
        "ok": False,
        "tool": "none",
        "detail": "本机没有 node，无法做 JS 语法检查",
    }


def check_shell(path: Path) -> dict:
    code, output = run_cmd(["bash", "-n", str(path)])
    result = {
        "path": str(path),
        "kind": "Shell",
        "ok": code == 0,
        "tool": "bash -n",
        "detail": output or ("语法通过" if code == 0 else "语法未通过"),
    }
    if shutil.which("shellcheck"):
        lint_code, lint_out = run_cmd(["shellcheck", str(path)])
        result["lint"] = {"tool": "shellcheck", "ok": lint_code == 0, "detail": lint_out or "无输出"}
        if lint_code != 0:
            result["ok"] = False
    return result


def check_with_tool(path: Path, kind: str, tool: str, cmd: list[str]) -> dict:
    if not shutil.which(cmd[0]):
        return {
            "path": str(path),
            "kind": kind,
            "ok": False,
            "tool": tool,
            "detail": f"本机没有 {cmd[0]}，未执行对应 lint",
        }
    code, output = run_cmd(cmd)
    return {
        "path": str(path),
        "kind": kind,
        "ok": code == 0,
        "tool": tool,
        "detail": output or ("检查通过" if code == 0 else "检查未通过"),
    }


def check_compile_in_temp(path: Path, kind: str, tool: str, builder) -> dict:
    binary = builder[0]
    if not shutil.which(binary):
        return {
            "path": str(path),
            "kind": kind,
            "ok": False,
            "tool": tool,
            "detail": f"本机没有 {binary}，未执行对应编译检查",
        }
    with tempfile.TemporaryDirectory(prefix="project-master-lint-") as tmp:
        cmd = builder + [tmp, str(path)]
        code, output = run_cmd(cmd)
    return {
        "path": str(path),
        "kind": kind,
        "ok": code == 0,
        "tool": tool,
        "detail": output or ("检查通过" if code == 0 else "检查未通过"),
    }


def check_file(path: Path) -> dict:
    if not path.is_file():
        return {"path": str(path), "kind": "未知", "ok": False, "tool": "none", "detail": "文件不存在"}
    suffix = path.suffix.lower()
    name = path.name
    if suffix == ".py":
        return check_python(path)
    if suffix == ".json":
        return check_json(path)
    if suffix in {".xml", ".plist"} or name == "AndroidManifest.xml":
        return check_xml(path)
    if suffix in {".js", ".mjs", ".cjs"}:
        return check_js(path)
    if suffix in {".ts", ".tsx"}:
        if shutil.which("tsc"):
            return check_with_tool(path, "TypeScript", "tsc", ["tsc", "--noEmit", "--pretty", "false", str(path)])
        return check_js(path) | {"kind": "TypeScript", "detail": "没有 tsc，已退回 node --check 或记录无法检查"}
    if suffix in {".sh", ".bash"} or name in {"gradlew"}:
        return check_shell(path)
    if suffix == ".java":
        return check_compile_in_temp(path, "Java", "javac", ["javac", "-Xlint", "-d"])
    if suffix == ".kt":
        return check_compile_in_temp(path, "Kotlin", "kotlinc", ["kotlinc", "-d"])
    if suffix == ".go":
        return check_with_tool(path, "Go", "gofmt", ["gofmt", "-e", str(path)])
    if suffix == ".rb":
        return check_with_tool(path, "Ruby", "ruby -c", ["ruby", "-c", str(path)])
    if suffix in {".yml", ".yaml"}:
        return {
            "path": str(path),
            "kind": "YAML",
            "ok": True,
            "tool": "none",
            "detail": "标准库不做 YAML lint。请人工核对接力和缩进，或在项目已有 yamllint 时再跑。",
        }
    return {
        "path": str(path),
        "kind": suffix or "无后缀",
        "ok": True,
        "tool": "none",
        "detail": "没有对应的自动语法检查，已跳过自动 lint",
    }


def render(results: list[dict]) -> str:
    lines = ["# 语法检查", ""]
    failed = 0
    for item in results:
        mark = "通过" if item.get("ok") else "未通过"
        if not item.get("ok"):
            failed += 1
        lines.append(f"- {item['path']} [{item.get('kind')}] {mark} · {item.get('tool')}：{item.get('detail')}")
        lint = item.get("lint")
        if lint:
            lint_mark = "通过" if lint.get("ok") else "未通过"
            lines.append(f"  - lint {lint.get('tool')} {lint_mark}：{lint.get('detail')}")
    lines += ["", f"合计 {len(results)} 个文件，未通过 {failed} 个。", "本次只读检查，没有改文件。"]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="按文件类型做只读语法或 lint 检查")
    parser.add_argument("paths", nargs="+", help="文件或目录")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    files = collect_files([Path(p) for p in args.paths])
    results = [check_file(path) for path in files]
    payload = {"results": results, "read_only": True}
    if args.json:
        json.dump(payload, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(render(results))
    return 0 if all(item.get("ok") for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
