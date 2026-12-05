#!/usr/bin/env python3
"""Self-check the Skill Researcher package: frontmatter, links, JSONL, scripts.

Example:
    python validate_package.py .
Exit code 0 = all checks pass, 1 = at least one failure.
"""

from __future__ import annotations

import json
import os
import py_compile
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

LINK_RX = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
ALLOWED_FM = {"name", "description"}
REQUIRED = ["SKILL.md", "modules", "references", "templates", "scripts", "database"]
MD_MAX_LINES = 500


def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    block = text[3:end].strip("\n")
    body = text[end + 4:]
    fm: dict[str, str] = {}
    for line in block.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip(">|").strip()
    return fm, body


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="Self-check the Skill Researcher package")
    ap.add_argument("path", nargs="?", default=".", help="skill package root (default: .)")
    args = ap.parse_args()
    root = os.path.abspath(args.path)
    if not os.path.isdir(root):
        print(f"[fail] not a directory: {root}")
        return 1
    checks: list[tuple[bool, str]] = []

    for name in REQUIRED:
        checks.append((os.path.exists(os.path.join(root, name)), f"存在 {name}"))

    skill_md = os.path.join(root, "SKILL.md")
    fm: dict = {}
    md_files: list[str] = []
    if os.path.isfile(skill_md):
        text = open(skill_md, encoding="utf-8", errors="replace").read()
        fm, body = parse_frontmatter(text)
        lines = len(body.splitlines())
        checks.append((bool(fm.get("name")), "frontmatter 有 name"))
        checks.append((bool(fm.get("description")), "frontmatter 有 description"))
        checks.append((len(fm.get("description", "")) >= 40, "description 足够长以承担触发"))
        extra = set(fm) - ALLOWED_FM
        checks.append((not extra, f"frontmatter 仅含 name/description（多余：{sorted(extra)}）"))
        nm = fm.get("name", "")
        checks.append((bool(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", nm)), f"name 为 kebab-case（{nm}）"))
        checks.append((lines < MD_MAX_LINES, f"SKILL.md 正文 {lines} 行 < {MD_MAX_LINES}"))
        checks.append((nm.lower() == os.path.basename(root).lower().replace("_", "-"),
                       "name 与目录名一致"))
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__")]
        for fn in filenames:
            if fn.endswith(".md"):
                md_files.append(os.path.join(dirpath, fn))

    broken: list[str] = []
    for path in md_files:
        text = open(path, encoding="utf-8", errors="replace").read()
        for target in LINK_RX.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")) or "{{" in target:
                continue
            clean = target.split("#")[0]
            if not clean:
                continue
            resolved = os.path.normpath(os.path.join(os.path.dirname(path), clean))
            if not os.path.exists(resolved):
                broken.append(f"{os.path.relpath(path, root)} -> {target}")
    checks.append((not broken, "Markdown 相对链接全部可解析" + (f"（坏链：{broken}）" if broken else "")))

    db_dir = os.path.join(root, "database")
    bad_jsonl = []
    if os.path.isdir(db_dir):
        for fn in sorted(os.listdir(db_dir)):
            if not fn.endswith(".jsonl"):
                continue
            with open(os.path.join(db_dir, fn), encoding="utf-8", errors="replace") as f:
                for i, line in enumerate(f, 1):
                    if not line.strip():
                        continue
                    try:
                        json.loads(line)
                    except json.JSONDecodeError as e:
                        bad_jsonl.append(f"{fn}:{i} {e.msg}")
    checks.append((not bad_jsonl, "database/*.jsonl 每行均为合法 JSON" + (f"（{bad_jsonl}）" if bad_jsonl else "")))

    scripts_dir = os.path.join(root, "scripts")
    py_files = sorted(f for f in os.listdir(scripts_dir) if f.endswith(".py")) if os.path.isdir(scripts_dir) else []
    checks.append((len(py_files) > 0, f"scripts 下有 {len(py_files)} 个脚本"))

    compile_err = []
    for fn in py_files:
        try:
            py_compile.compile(os.path.join(scripts_dir, fn), doraise=True,
                               cfile=os.path.join(os.environ.get("TEMP", "/tmp"), fn + "c"))
        except py_compile.PyCompileError as e:
            compile_err.append(f"{fn}: {e.msg}")
    checks.append((not compile_err, "脚本可编译" + (f"（{compile_err}）" if compile_err else "")))

    help_err = []
    for fn in py_files:
        try:
            p = subprocess.run([sys.executable, os.path.join(scripts_dir, fn), "--help"],
                               capture_output=True, text=True, timeout=30,
                               encoding="utf-8", errors="replace")
            if p.returncode != 0:
                help_err.append(f"{fn}: exit {p.returncode} {p.stderr.strip()[:120]}")
        except Exception as e:  # noqa: BLE001
            help_err.append(f"{fn}: {e}")
    checks.append((not help_err, "脚本 --help 可执行" + (f"（{help_err}）" if help_err else "")))

    width = max(len(d) for _, d in checks)
    ok_all = True
    for ok, desc in checks:
        ok_all &= ok
        print(f"[{'PASS' if ok else 'FAIL'}] {desc}")
    print()
    print(f"{sum(1 for ok, _ in checks if ok)}/{len(checks)} passed -> {root}")
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
